"""Crea un usuario. La contraseña se pide por teclado (no queda en el historial del shell).
Uso:  python create_user.py <usuario> <viewer|analyst|admin>"""
import getpass
import sqlite3
import sys

from app.db import get_conn, init_db
from app.security import create_user

if len(sys.argv) != 3 or sys.argv[2] not in ("viewer", "analyst", "admin"):
    sys.exit("Uso: python create_user.py <usuario> <viewer|analyst|admin>")

username, role = sys.argv[1], sys.argv[2]
password = getpass.getpass("Contraseña (mín. 12 caracteres, letras y números): ")
if password != getpass.getpass("Repite la contraseña: "):
    sys.exit("Las contraseñas no coinciden.")

init_db()
conn = get_conn()
try:
    create_user(conn, username, password, role)
    print(f"Usuario '{username}' creado con rol '{role}'.")
except ValueError as e:
    sys.exit(str(e))
except sqlite3.IntegrityError:
    sys.exit("Ese usuario ya existe.")
finally:
    conn.close()
