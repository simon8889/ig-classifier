"""Configuración centralizada. Los secretos SOLO vienen del entorno (.env), nunca del código."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent


def _required(name: str, min_len: int = 1) -> str:
    value = os.getenv(name, "")
    if len(value) < min_len:
        raise RuntimeError(
            f"Falta la variable {name} (o es demasiado corta, mínimo {min_len} caracteres). "
            "Revisa tu archivo .env."
        )
    return value


# --- Secretos ---
JWT_SECRET = _required("JWT_SECRET", 32)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# --- Parámetros ---
JWT_MINUTES = int(os.getenv("JWT_MINUTES", "30"))
DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "data" / "odsc.db"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
GEMINI_FALLBACK_MODELS = [
    m.strip() for m in os.getenv("GEMINI_FALLBACK_MODELS", "").split(",") if m.strip()
]
DEBUG = os.getenv("DEBUG", "false").lower() == "true"

# Roles del sistema: al crear la BD se crea un usuario predeterminado por cada uno.
DEFAULT_ROLES = ("viewer", "analyst", "admin")

# El LLM se usa solo si hay API key y no se desactiva explícitamente.
USE_LLM = os.getenv("USE_LLM", "true").lower() != "false" and bool(GEMINI_API_KEY)

# --- Limitación de solicitudes (por minuto) y bloqueo de cuenta ---
LOGIN_RATE = int(os.getenv("LOGIN_RATE_PER_MIN", "10"))
API_RATE = int(os.getenv("API_RATE_PER_MIN", "60"))
LLM_RATE = int(os.getenv("LLM_RATE_PER_MIN", "10"))
MAX_FAILED_LOGINS = 5
LOCK_MINUTES = 5

# --- Límites de entrada ---
MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_TEXT_CHARS = 2200  # límite de caracteres de un caption de Instagram
