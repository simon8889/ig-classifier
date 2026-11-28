"""Autenticación, autorización por roles, hashing de contraseñas y limitación de solicitudes."""
import hashlib
import hmac
import os
import re
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from . import config
from .db import audit, get_db, now_iso

# ---------------------------------------------------------------- contraseñas
_SCRYPT = dict(n=2**14, r=8, p=1, dklen=32)


def hash_password(password: str) -> str:
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, **_SCRYPT)
    return f"scrypt${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, salt_hex, digest_hex = stored.split("$")
        digest = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt_hex), **_SCRYPT)
        return hmac.compare_digest(digest.hex(), digest_hex)
    except (ValueError, TypeError):
        return False


# Hash ficticio: se verifica aunque el usuario no exista, para igualar tiempos de respuesta
# y no revelar qué usuarios existen.
DUMMY_HASH = hash_password("contrasena-ficticia-para-tiempos")


def check_password_policy(password: str) -> None:
    if len(password) < 12 or not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        raise ValueError("La contraseña debe tener al menos 12 caracteres, con letras y números.")


def create_user(conn, username: str, password: str, role: str) -> None:
    check_password_policy(password)
    conn.execute(
        "INSERT INTO users (username, password_hash, role, created_at) VALUES (?,?,?,?)",
        (username, hash_password(password), role, now_iso()),
    )
    conn.commit()
    audit(conn, "cli", "USER_CREATED", username, f"rol={role}")


# ---------------------------------------------------------------- JWT
def create_token(username: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "role": role,
        "iat": now,
        "exp": now + timedelta(minutes=config.JWT_MINUTES),
    }
    return jwt.encode(payload, config.JWT_SECRET, algorithm="HS256")


# ---------------------------------------------------------------- rate limit
_hits: dict[str, deque] = defaultdict(deque)
_rl_lock = threading.Lock()


def rate_limit(key: str, limit: int, window: int = 60) -> None:
    now = time.monotonic()
    with _rl_lock:
        q = _hits[key]
        while q and now - q[0] > window:
            q.popleft()
        if len(q) >= limit:
            raise HTTPException(
                429, "Demasiadas solicitudes. Intenta de nuevo en un momento.",
                headers={"Retry-After": str(window)},
            )
        q.append(now)


def reset_rate_limits() -> None:
    with _rl_lock:
        _hits.clear()


# ---------------------------------------------------------------- dependencias
bearer = HTTPBearer(auto_error=False)


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "desconocida"


def current_user(
    request: Request,
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    conn=Depends(get_db),
) -> dict:
    ip = client_ip(request)
    unauthorized = HTTPException(401, "No autenticado.", headers={"WWW-Authenticate": "Bearer"})
    if creds is None:
        audit(conn, "anon", "AUTH_MISSING", request.url.path, "", ip)
        raise unauthorized
    try:
        payload = jwt.decode(
            creds.credentials, config.JWT_SECRET, algorithms=["HS256"],
            options={"require": ["exp", "sub"]},
        )
    except jwt.PyJWTError:
        audit(conn, "anon", "TOKEN_INVALID", request.url.path, "", ip)
        raise unauthorized
    row = conn.execute(
        "SELECT username, role FROM users WHERE username = ?", (payload["sub"],)
    ).fetchone()
    if row is None:  # usuario eliminado => token deja de servir
        audit(conn, "anon", "TOKEN_UNKNOWN_USER", request.url.path, "", ip)
        raise unauthorized
    rate_limit(f"api:{row['username']}", config.API_RATE, 60)
    return {"username": row["username"], "role": row["role"]}


def require_role(*roles: str):
    """Autorización: el rol se lee de la BD (no del token), así un cambio de rol aplica de inmediato."""

    def dependency(request: Request, user=Depends(current_user), conn=Depends(get_db)) -> dict:
        if user["role"] not in roles:
            audit(conn, user["username"], "ACCESS_DENIED", request.url.path,
                  f"rol={user['role']} requerido={'/'.join(roles)}", client_ip(request))
            raise HTTPException(403, "No tiene permisos para esta operación.")
        return user

    return dependency
