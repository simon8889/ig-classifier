import os
import sys
import tempfile
from pathlib import Path

# Entorno de prueba: BD temporal, sin LLM y sin depender de tu .env real.
os.environ["JWT_SECRET"] = "secreto-solo-para-pruebas-" + "x" * 32
os.environ["DB_PATH"] = str(Path(tempfile.mkdtemp()) / "test.db")
os.environ["USE_LLM"] = "false"
os.environ["LOGIN_RATE_PER_MIN"] = "1000"
os.environ["API_RATE_PER_MIN"] = "1000"
os.environ["DEFAULT_ADMIN_PASSWORD"] = "DefaultAdmin2026!"
os.environ["DEFAULT_ANALYST_PASSWORD"] = "DefaultAnalyst2026!"
os.environ.pop("DEFAULT_VIEWER_PASSWORD", None)  # se genera aleatoria
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from fastapi.testclient import TestClient

from app.db import get_conn
from app.main import app
from app.security import create_user

PASSWORDS = {"admin1": "ClaveAdmin2026!", "analyst1": "ClaveAnalista2026!", "viewer1": "ClaveLector2026!",
             "locktest": "ClaveBloqueo2026!"}
ROLES = {"admin1": "admin", "analyst1": "analyst", "viewer1": "viewer", "locktest": "analyst"}


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        conn = get_conn()
        for u, pw in PASSWORDS.items():
            create_user(conn, u, pw, ROLES[u])
        conn.close()
        yield c


def auth(client, user):
    r = client.post("/auth/login", json={"username": user, "password": PASSWORDS[user]})
    assert r.status_code == 200
    return {"Authorization": "Bearer " + r.json()["access_token"]}


@pytest.fixture()
def analyst(client):
    return auth(client, "analyst1")


@pytest.fixture()
def viewer(client):
    return auth(client, "viewer1")


@pytest.fixture()
def admin(client):
    return auth(client, "admin1")
