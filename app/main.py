import csv
import hashlib
import io
import json
import logging
import re
import sqlite3
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, File, HTTPException, Query, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError

from . import analyzer, config
from .db import audit, get_conn, get_db, init_db, now_iso, verify_audit_chain
from .mock_instagram import router as mock_router
from .schemas import BatchIn, LoginIn, PostIn, ReviewIn, TokenOut
from .security import (DUMMY_HASH, client_ip, create_token, rate_limit, require_role,
                       verify_password)

log = logging.getLogger("odsc")
STATIC = config.BASE_DIR / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ODSC - Clasificador seguro de publicaciones",
    docs_url="/docs" if config.DEBUG else None,
    redoc_url=None,
    openapi_url="/openapi.json" if config.DEBUG else None,
    lifespan=lifespan,
)
app.include_router(mock_router)
app.mount("/static", StaticFiles(directory=STATIC), name="static")


# ------------------------------------------------------------- cabeceras y errores
@app.middleware("http")
async def security_headers(request: Request, call_next):
    resp = await call_next(request)
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    if not config.DEBUG:
        resp.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' blob:; frame-ancestors 'none'")
    if not request.url.path.startswith("/static"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # No se devuelve ni se registra el valor recibido (podría contener contraseñas o datos personales).
    conn = get_conn()
    try:
        audit(conn, "anon", "VALIDATION_ERROR", request.url.path, "", client_ip(request))
    finally:
        conn.close()
    detail = [{"campo": ".".join(str(p) for p in e["loc"]), "error": e["msg"]} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": detail})


@app.exception_handler(Exception)
async def unexpected_handler(request: Request, exc: Exception):
    log.exception("Error no controlado")
    return JSONResponse(status_code=500, content={"detail": "Error interno del servidor."})


# ------------------------------------------------------------- utilidades
def content_hash(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text.strip().lower())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def post_out(row) -> dict:
    d = dict(row)
    d.pop("content_hash", None)
    d["indicators"] = json.loads(d["indicators"])
    d["needs_review"] = bool(d["needs_review"])
    d["final_category"] = d["human_category"] or d["category"]
    return d


def is_duplicate(conn, external_id: str, text: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM posts WHERE external_id = ? OR content_hash = ?",
        (external_id, content_hash(text)),
    ).fetchone() is not None


def insert_post(conn, user: dict, p: PostIn, result: dict, source: str) -> dict:
    try:
        cur = conn.execute(
            "INSERT INTO posts (external_id, content_hash, text, author_handle, source, category, "
            "confidence, indicators, risk_level, needs_review, engine, rationale, created_at, created_by) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (p.external_id, content_hash(p.text), p.text, p.author_handle, source, result["category"],
             result["confidence"], json.dumps(result["indicators"]), result["risk_level"],
             int(result["needs_review"]), result["engine"], result["rationale"], now_iso(),
             user["username"]),
        )
    except sqlite3.IntegrityError:
        conn.rollback()
        raise HTTPException(409, "Publicación duplicada.")
    conn.commit()
    return post_out(conn.execute("SELECT * FROM posts WHERE id = ?", (cur.lastrowid,)).fetchone())


def sniff_image(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


# ------------------------------------------------------------- páginas
@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC / "index.html")


# ------------------------------------------------------------- autenticación
@app.post("/auth/login", response_model=TokenOut)
def login(request: Request, body: LoginIn, conn=Depends(get_db)):
    ip = client_ip(request)
    rate_limit(f"login:{ip}", config.LOGIN_RATE, 60)
    now = datetime.now(timezone.utc)
    generic = HTTPException(401, "Credenciales inválidas o cuenta bloqueada temporalmente.")

    user = conn.execute("SELECT * FROM users WHERE username = ?", (body.username,)).fetchone()
    if user and user["locked_until"] and datetime.fromisoformat(user["locked_until"]) > now:
        audit(conn, body.username, "LOGIN_LOCKED", "/auth/login", "", ip)
        raise generic

    ok = verify_password(body.password, user["password_hash"] if user else DUMMY_HASH)
    if not (user and ok):
        if user:
            attempts = user["failed_attempts"] + 1
            locked = None
            if attempts >= config.MAX_FAILED_LOGINS:
                locked = (now + timedelta(minutes=config.LOCK_MINUTES)).isoformat()
                attempts = 0
            conn.execute("UPDATE users SET failed_attempts=?, locked_until=? WHERE id=?",
                         (attempts, locked, user["id"]))
            conn.commit()
        audit(conn, body.username, "LOGIN_FAIL", "/auth/login", "", ip)
        raise generic

    conn.execute("UPDATE users SET failed_attempts=0, locked_until=NULL WHERE id=?", (user["id"],))
    conn.commit()
    audit(conn, user["username"], "LOGIN_OK", "/auth/login", f"rol={user['role']}", ip)
    return TokenOut(access_token=create_token(user["username"], user["role"]),
                    role=user["role"], expires_in=config.JWT_MINUTES * 60)


# ------------------------------------------------------------- publicaciones
@app.post("/posts", status_code=201)
def create_post(request: Request, body: PostIn,
                user=Depends(require_role("analyst", "admin")), conn=Depends(get_db)):
    if is_duplicate(conn, body.external_id, body.text):
        audit(conn, user["username"], "POST_DUPLICATE", body.external_id, "", client_ip(request))
        raise HTTPException(409, "Publicación duplicada.")
    if config.USE_LLM:
        rate_limit(f"llm:{user['username']}", config.LLM_RATE, 60)
    result = analyzer.analyze_text(body.text)
    post = insert_post(conn, user, body, result, "manual")
    audit(conn, user["username"], "POST_ANALYZED", body.external_id,
          f"categoria={post['category']} motor={post['engine']}", client_ip(request))
    return post


@app.post("/posts/batch", status_code=200)
def create_batch(request: Request, body: BatchIn,
                 user=Depends(require_role("analyst", "admin")), conn=Depends(get_db)):
    """Análisis masivo: SOLO motor de reglas (determinista y reproducible, sin consumir cuota del LLM)."""
    summary = {"creadas": 0, "duplicadas": 0, "resultados": []}
    for p in body.posts:
        if is_duplicate(conn, p.external_id, p.text):
            summary["duplicadas"] += 1
            summary["resultados"].append({"external_id": p.external_id, "estado": "duplicada"})
            continue
        post = insert_post(conn, user, p, analyzer.finalize(analyzer.analyze_rules(p.text)), "batch")
        summary["creadas"] += 1
        summary["resultados"].append({"external_id": p.external_id, "estado": "creada", "id": post["id"],
                                      "category": post["category"]})
    audit(conn, user["username"], "BATCH_ANALYZED", "/posts/batch",
          f"creadas={summary['creadas']} duplicadas={summary['duplicadas']}", client_ip(request))
    return summary


@app.post("/posts/image", status_code=201)
def create_from_image(request: Request, image: UploadFile = File(...),
                      user=Depends(require_role("analyst", "admin")), conn=Depends(get_db)):
    data = image.file.read(config.MAX_IMAGE_BYTES + 1)
    if len(data) > config.MAX_IMAGE_BYTES:
        raise HTTPException(413, "La imagen supera los 5 MB.")
    mime = sniff_image(data)  # se valida el contenido real, no la cabecera enviada por el cliente
    if mime is None:
        raise HTTPException(415, "Formato no soportado. Usa PNG, JPG o WEBP.")
    if not config.USE_LLM:
        raise HTTPException(503, "El análisis de imágenes requiere el servicio de IA (GEMINI_API_KEY).")
    rate_limit(f"llm:{user['username']}", config.LLM_RATE, 60)

    try:
        text, result = analyzer.analyze_image(data, mime)
    except analyzer.AnalysisUnavailable:
        raise HTTPException(503, "Servicio de análisis no disponible. Intenta de nuevo.")
    try:
        p = PostIn(external_id="img-" + hashlib.sha256(data).hexdigest()[:16], text=text[:config.MAX_TEXT_CHARS])
    except ValidationError:
        raise HTTPException(422, "No se pudo extraer texto suficiente de la imagen.")
    if is_duplicate(conn, p.external_id, p.text):
        raise HTTPException(409, "Publicación duplicada.")
    post = insert_post(conn, user, p, result, "image")  # la imagen NO se guarda (minimización de datos)
    audit(conn, user["username"], "IMAGE_ANALYZED", p.external_id,
          f"categoria={post['category']}", client_ip(request))
    return post


@app.get("/posts")
def list_posts(needs_review: bool | None = None, limit: int = Query(50, ge=1, le=200),
               offset: int = Query(0, ge=0),
               user=Depends(require_role("viewer", "analyst", "admin")), conn=Depends(get_db)):
    sql, args = "SELECT * FROM posts", []
    if needs_review is not None:
        sql += " WHERE needs_review = ?"
        args.append(int(needs_review))
    sql += " ORDER BY id DESC LIMIT ? OFFSET ?"
    rows = conn.execute(sql, (*args, limit, offset)).fetchall()
    return [post_out(r) for r in rows]


@app.patch("/posts/{post_id}/review")
def review_post(request: Request, post_id: int, body: ReviewIn,
                user=Depends(require_role("analyst", "admin")), conn=Depends(get_db)):
    row = conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "Publicación no encontrada.")
    conn.execute(
        "UPDATE posts SET human_category=?, human_notes=?, reviewed_by=?, reviewed_at=?, needs_review=0 "
        "WHERE id=?",
        (body.human_category, body.notes, user["username"], now_iso(), post_id),
    )
    conn.commit()
    audit(conn, user["username"], "POST_REVIEWED", str(post_id),
          f"{row['category']} -> {body.human_category}", client_ip(request))
    return post_out(conn.execute("SELECT * FROM posts WHERE id = ?", (post_id,)).fetchone())


# ------------------------------------------------------------- reportes
def _safe_cell(v) -> str:
    """Evita inyección de fórmulas al abrir el CSV en Excel/Sheets."""
    s = "" if v is None else str(v)
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s


@app.get("/reports/export")
def export_report(request: Request, format: str = Query("csv", pattern="^(csv|json)$"),
                  user=Depends(require_role("analyst", "admin")), conn=Depends(get_db)):
    rows = [post_out(r) for r in conn.execute("SELECT * FROM posts ORDER BY id")]
    audit(conn, user["username"], "REPORT_EXPORTED", format, f"filas={len(rows)}", client_ip(request))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    if format == "json":
        return Response(json.dumps(rows, ensure_ascii=False, indent=2), media_type="application/json",
                        headers={"Content-Disposition": f'attachment; filename="reporte_{stamp}.json"'})
    cols = ["id", "external_id", "created_at", "category", "confidence", "risk_level", "indicators",
            "needs_review", "human_category", "final_category", "reviewed_by", "engine", "text"]
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(cols)
    for r in rows:
        r = {**r, "indicators": ";".join(r["indicators"])}
        w.writerow([_safe_cell(r[c]) for c in cols])
    return Response(buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="reporte_{stamp}.csv"'})


# ------------------------------------------------------------- auditoría (solo admin)
@app.get("/audit")
def get_audit(limit: int = Query(100, ge=1, le=500), user=Depends(require_role("admin")),
              conn=Depends(get_db)):
    rows = conn.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
    return [dict(r) for r in rows]


@app.get("/audit/verify")
def audit_verify(request: Request, user=Depends(require_role("admin")), conn=Depends(get_db)):
    result = verify_audit_chain(conn)
    audit(conn, user["username"], "AUDIT_VERIFIED", "/audit/verify", f"valida={result['valid']}",
          client_ip(request))
    return result
