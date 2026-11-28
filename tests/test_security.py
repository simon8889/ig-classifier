"""Pruebas de seguridad del prototipo (ejecutar con:  python -m pytest -v).
Cada prueba corresponde a un caso de la sección 5.11 del examen."""
import sqlite3

import jwt
import pytest

from app import config
from app.db import get_conn
from .conftest import PASSWORDS, auth  # noqa: F401

import itertools
_n = itertools.count(1)


def post(client, headers, text="Según el boletín oficial, habrá cierre de vía el lunes.", ext=None):
    ext = ext or f"t-{next(_n):04d}"
    return client.post("/posts", headers=headers, json={"external_id": ext, "text": text})


# 1. Acceso con credenciales válidas
def test_01_login_valido(client):
    r = client.post("/auth/login", json={"username": "analyst1", "password": PASSWORDS["analyst1"]})
    assert r.status_code == 200 and r.json()["token_type"] == "bearer"


# 2. Acceso con credenciales inválidas (mismo mensaje para usuario inexistente y clave errada)
def test_02_login_invalido(client):
    bad_pw = client.post("/auth/login", json={"username": "analyst1", "password": "incorrecta-123"})
    no_user = client.post("/auth/login", json={"username": "fantasma", "password": "incorrecta-123"})
    assert bad_pw.status_code == no_user.status_code == 401
    assert bad_pw.json() == no_user.json()


# 3. Solicitud sin autenticación y con token manipulado
def test_03_sin_autenticacion(client, analyst):
    assert client.get("/posts").status_code == 401
    forged = jwt.encode({"sub": "admin1", "exp": 9999999999}, "otro-secreto-" + "y" * 32, algorithm="HS256")
    assert client.get("/posts", headers={"Authorization": "Bearer " + forged}).status_code == 401
    assert client.get("/posts", headers={"Authorization": "Bearer basura"}).status_code == 401


# 4. Datos incompletos
def test_04_datos_incompletos(client, analyst):
    assert client.post("/posts", headers=analyst, json={"external_id": "abc-1"}).status_code == 422
    assert client.post("/posts", headers=analyst, json={"text": "hola mundo"}).status_code == 422
    assert client.post("/posts", headers=analyst, json={}).status_code == 422


# 5. Datos con formato incorrecto
@pytest.mark.parametrize("payload", [
    {"external_id": "con espacios <script>", "text": "texto válido"},
    {"external_id": "ok-123", "text": "x" * (config.MAX_TEXT_CHARS + 1)},
    {"external_id": "ok-124", "text": "texto válido", "author_handle": "no válido!!"},
    {"external_id": "ok-125", "text": "texto válido", "campo_extra": "no permitido"},
    {"external_id": 12345, "text": ["lista"]},
])
def test_05_formato_incorrecto(client, analyst, payload):
    assert client.post("/posts", headers=analyst, json=payload).status_code == 422


# 6. Registro duplicado (mismo id, o mismo contenido con otro id)
def test_06_duplicado(client, analyst):
    assert post(client, analyst, "Contenido único para prueba de duplicados 01", "dup-0001").status_code == 201
    assert post(client, analyst, "Otro texto distinto aquí mismo", "dup-0001").status_code == 409
    assert post(client, analyst, "contenido   ÚNICO para prueba de duplicados 01", "dup-0002").status_code == 409


# 7. Operación sin autorización (RBAC)
def test_07_sin_autorizacion(client, viewer, analyst):
    assert post(client, viewer).status_code == 403
    assert client.get("/reports/export", headers=viewer).status_code == 403
    assert client.get("/audit", headers=analyst).status_code == 403
    assert client.get("/posts", headers=viewer).status_code == 200  # el lector sí puede consultar


# 8. Registros de auditoría: existen, son íntegros y no se pueden alterar
def test_08_auditoria(client, admin):
    r = client.get("/audit", headers=admin)
    acciones = {e["action"] for e in r.json()}
    assert {"LOGIN_OK", "LOGIN_FAIL", "ACCESS_DENIED", "AUTH_MISSING"} <= acciones
    assert client.get("/audit/verify", headers=admin).json()["valid"] is True
    conn = get_conn()
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("UPDATE audit_log SET actor='intruso' WHERE id=1")
    with pytest.raises(sqlite3.DatabaseError):
        conn.execute("DELETE FROM audit_log WHERE id=1")
    conn.close()


# 9. Bloqueo de cuenta tras intentos fallidos repetidos
def test_09_bloqueo_de_cuenta(client):
    for _ in range(config.MAX_FAILED_LOGINS):
        client.post("/auth/login", json={"username": "locktest", "password": "incorrecta-123"})
    r = client.post("/auth/login", json={"username": "locktest", "password": PASSWORDS["locktest"]})
    assert r.status_code == 401  # bloqueada aunque la clave ahora sea correcta


# 10. Revisión humana y trazabilidad del cambio
def test_10_revision_humana(client, analyst, admin):
    pid = post(client, analyst, "Dicen que mañana pasa algo grande en el centro.", "rev-0001").json()["id"]
    r = client.patch(f"/posts/{pid}/review", headers=analyst,
                     json={"human_category": "opinion", "notes": "Es una especulación personal."})
    assert r.status_code == 200 and r.json()["final_category"] == "opinion" and r.json()["needs_review"] is False
    assert client.patch(f"/posts/{pid}/review", headers=analyst, json={"human_category": "inventada"}).status_code == 422
    assert client.patch("/posts/999999/review", headers=analyst, json={"human_category": "opinion"}).status_code == 404
    acciones = [e["action"] for e in client.get("/audit", headers=admin).json()]
    assert "POST_REVIEWED" in acciones


# 11. Exportación segura (CSV sin inyección de fórmulas)
def test_11_exportacion(client, analyst):
    post(client, analyst, "=HYPERLINK(\"http://malo.example\",\"clic\") texto con fórmula", "csv-0001")
    csv_text = client.get("/reports/export?format=csv", headers=analyst).text
    assert "'=HYPERLINK" in csv_text
    assert isinstance(client.get("/reports/export?format=json", headers=analyst).json(), list)
    assert client.get("/reports/export?format=xml", headers=analyst).status_code == 422


# 12. Subida de imagen: se valida el contenido real del archivo
def test_12_imagen_invalida(client, analyst):
    r = client.post("/posts/image", headers=analyst,
                    files={"image": ("falso.png", b"esto no es una imagen", "image/png")})
    assert r.status_code == 415


# Usuarios predeterminados: uno por rol al crear la BD, sin duplicarse al reiniciar
def test_usuarios_predeterminados_por_rol(client):
    from app.db import init_db
    init_db()
    conn = get_conn()
    rows = conn.execute(
        "SELECT username, role FROM users WHERE username IN ('admin','analyst','viewer')"
    ).fetchall()
    conn.close()
    assert sorted((r["username"], r["role"]) for r in rows) == [
        ("admin", "admin"), ("analyst", "analyst"), ("viewer", "viewer")]
    r = client.post("/auth/login", json={"username": "admin", "password": "DefaultAdmin2026!"})
    assert r.status_code == 200
