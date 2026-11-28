"""Base de datos SQLite y registro de auditoría con cadena de hashes (tamper-evident)."""
import hashlib
import os
import re
import secrets
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

from . import config

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('viewer','analyst','admin')),
    failed_attempts INTEGER NOT NULL DEFAULT 0,
    locked_until TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    external_id TEXT NOT NULL UNIQUE,
    content_hash TEXT NOT NULL UNIQUE,
    text TEXT NOT NULL,
    author_handle TEXT,
    source TEXT NOT NULL,
    category TEXT NOT NULL,
    confidence REAL NOT NULL,
    indicators TEXT NOT NULL,
    risk_level TEXT NOT NULL,
    needs_review INTEGER NOT NULL,
    engine TEXT NOT NULL,
    rationale TEXT NOT NULL,
    created_at TEXT NOT NULL,
    created_by TEXT NOT NULL,
    human_category TEXT,
    human_notes TEXT,
    reviewed_by TEXT,
    reviewed_at TEXT
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts TEXT NOT NULL,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    target TEXT NOT NULL,
    detail TEXT NOT NULL,
    ip TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    hash TEXT NOT NULL
);

-- El registro de auditoría es de solo-añadir: no se puede modificar ni borrar.
CREATE TRIGGER IF NOT EXISTS audit_no_update BEFORE UPDATE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log es append-only'); END;
CREATE TRIGGER IF NOT EXISTS audit_no_delete BEFORE DELETE ON audit_log
BEGIN SELECT RAISE(ABORT, 'audit_log es append-only'); END;
"""

GENESIS = "0" * 64
_audit_lock = threading.Lock()


def get_conn() -> sqlite3.Connection:
    Path(config.DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
        _seed_default_users(conn)
    finally:
        conn.close()


def _seed_default_users(conn) -> None:
    """Si la BD no tiene usuarios, crea uno por rol (usuario = nombre del rol).
    La contraseña sale de DEFAULT_<ROL>_PASSWORD; si no está definida se genera una
    aleatoria y se muestra una única vez por consola."""
    if conn.execute("SELECT 1 FROM users LIMIT 1").fetchone():
        return
    from .security import check_password_policy, hash_password  # evita import circular

    generated = []
    for role in config.DEFAULT_ROLES:
        password = os.getenv(f"DEFAULT_{role.upper()}_PASSWORD", "")
        if password:
            check_password_policy(password)
        else:
            password = secrets.token_urlsafe(12) + "9a"
            generated.append((role, password))
        conn.execute(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?,?,?,?)",
            (role, hash_password(password), role, now_iso()),
        )
    conn.commit()
    for role in config.DEFAULT_ROLES:
        audit(conn, "system", "USER_CREATED", role, f"rol={role} (usuario predeterminado)")
    if generated:
        lines = "\n".join(f"  {r:<8} -> {pw}" for r, pw in generated)
        print(
            "\n[init_db] Usuarios predeterminados creados (cambia o guarda estas contraseñas, "
            f"no se volverán a mostrar):\n{lines}\n",
            flush=True,
        )


def get_db():
    """Dependencia de FastAPI: una conexión por solicitud."""
    conn = get_conn()
    try:
        yield conn
    finally:
        conn.close()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _clean(value: str, limit: int = 300) -> str:
    """Evita inyección en logs (saltos de línea) y limita el tamaño."""
    return re.sub(r"[\r\n\t]+", " ", str(value))[:limit]


def _digest(ts, actor, action, target, detail, ip, prev_hash) -> str:
    payload = "|".join([ts, actor, action, target, detail, ip, prev_hash])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def audit(conn, actor: str, action: str, target: str = "", detail: str = "", ip: str = "") -> None:
    """Registra un evento encadenando su hash con el del evento anterior."""
    actor, action, target, detail, ip = (_clean(x) for x in (actor, action, target, detail, ip))
    with _audit_lock:
        last = conn.execute("SELECT hash FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
        prev_hash = last["hash"] if last else GENESIS
        ts = now_iso()
        h = _digest(ts, actor, action, target, detail, ip, prev_hash)
        conn.execute(
            "INSERT INTO audit_log (ts, actor, action, target, detail, ip, prev_hash, hash) "
            "VALUES (?,?,?,?,?,?,?,?)",
            (ts, actor, action, target, detail, ip, prev_hash, h),
        )
        conn.commit()


def verify_audit_chain(conn) -> dict:
    """Recalcula toda la cadena; detecta cualquier alteración de los registros."""
    prev = GENESIS
    count = 0
    for r in conn.execute("SELECT * FROM audit_log ORDER BY id ASC"):
        expected = _digest(r["ts"], r["actor"], r["action"], r["target"], r["detail"], r["ip"], prev)
        if r["prev_hash"] != prev or r["hash"] != expected:
            return {"valid": False, "entries": count, "first_invalid_id": r["id"]}
        prev = r["hash"]
        count += 1
    return {"valid": True, "entries": count, "first_invalid_id": None}
