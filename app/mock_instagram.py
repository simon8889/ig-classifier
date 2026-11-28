"""API LOCAL SIMULADA con forma parecida a la Instagram Graph API.
No se conecta a Instagram: sirve publicaciones ficticias de data/posts_demo.json."""
import json

from fastapi import APIRouter, Depends, Query

from . import config
from .security import require_role

router = APIRouter(prefix="/mock-instagram/v1", tags=["mock-instagram"])
_DATA = config.BASE_DIR / "data" / "posts_demo.json"


@router.get("/media")
def list_media(
    limit: int = Query(25, ge=1, le=50),
    after: int = Query(0, ge=0),
    user=Depends(require_role("analyst", "admin")),
):
    items = json.loads(_DATA.read_text(encoding="utf-8"))
    page = items[after:after + limit]
    nxt = after + limit if after + limit < len(items) else None
    return {
        # La etiqueta esperada NO se expone: simula una fuente real sin respuestas.
        "data": [
            {"id": p["id"], "username": p["username"], "caption": p["caption"], "timestamp": p["timestamp"]}
            for p in page
        ],
        "paging": {"next_after": nxt},
    }
