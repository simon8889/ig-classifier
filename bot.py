"""
Bot de análisis: lee publicaciones de la API local simulada, las envía al backend para su
clasificación, descarga el reporte (CSV y JSON) y compara contra las etiquetas esperadas.

Credenciales por variables de entorno (no por argumentos, para que no queden en el historial):
    BOT_USER, BOT_PASSWORD, y opcionalmente BOT_BASE_URL (por defecto http://127.0.0.1:8000)
"""
import json
import os
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import httpx

BASE = os.getenv("BOT_BASE_URL", "http://127.0.0.1:8000")
USER, PASSWORD = os.getenv("BOT_USER"), os.getenv("BOT_PASSWORD")
DATA = Path(__file__).parent / "data" / "posts_demo.json"
OUT = Path(__file__).parent / "reports"


def main() -> None:
    if not USER or not PASSWORD:
        sys.exit("Define BOT_USER y BOT_PASSWORD (un usuario con rol analyst o admin).")

    with httpx.Client(base_url=BASE, timeout=30) as http:
        r = http.post("/auth/login", json={"username": USER, "password": PASSWORD})
        if r.status_code != 200:
            sys.exit(f"Login fallido ({r.status_code}).")
        http.headers["Authorization"] = f"Bearer {r.json()['access_token']}"

        # 1) Leer de la fuente simulada (paginada)
        media, after = [], 0
        while after is not None:
            page = http.get("/mock-instagram/v1/media", params={"limit": 25, "after": after})
            page.raise_for_status()
            body = page.json()
            media += body["data"]
            after = body["paging"]["next_after"]
        print(f"Leídas {len(media)} publicaciones de la API simulada.")

        # 2) Clasificar en el backend
        posts = [{"external_id": m["id"], "text": m["caption"], "author_handle": m["username"]} for m in media]
        r = http.post("/posts/batch", json={"posts": posts})
        r.raise_for_status()
        s = r.json()
        print(f"Creadas: {s['creadas']} | Duplicadas (omitidas): {s['duplicadas']}")

        # 3) Reportes
        OUT.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        for fmt in ("csv", "json"):
            rep = http.get("/reports/export", params={"format": fmt})
            rep.raise_for_status()
            (OUT / f"reporte_{stamp}.{fmt}").write_bytes(rep.content)
            if fmt == "json":
                rows = rep.json()
        print(f"Reportes guardados en {OUT}/")

    # 4) Evaluación contra etiquetas esperadas (para discutir falsos positivos/negativos)
    expected = {p["id"]: p for p in json.loads(DATA.read_text(encoding="utf-8"))}
    ok = 0
    confusion = Counter()
    fp = fn = 0
    for r in rows:
        exp = expected.get(r["external_id"])
        if not exp:
            continue
        ok += r["category"] == exp["expected"]
        confusion[(exp["expected"], r["category"])] += 1
        flagged = r["risk_level"] in ("medio", "alto")
        fp += flagged and not exp["misleading"]
        fn += (not flagged) and exp["misleading"]

    n = sum(confusion.values())
    print(f"\nExactitud de categoría: {ok}/{n}")
    print(f"Falsos positivos de riesgo (marcada medio/alto sin ser engañosa): {fp}")
    print(f"Falsos negativos de riesgo (engañosa marcada como bajo): {fn}")
    print("\nMatriz (esperada -> obtenida):")
    for (e, o), c in sorted(confusion.items()):
        print(f"  {e:24s} -> {o:24s} {c}")


if __name__ == "__main__":
    main()
