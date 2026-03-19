# app/database.py
import pymysql
import pymysql.cursors
from contextlib import contextmanager

# ── Cambia estos valores por los de tu MySQL ──────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "port":     3306,
    "user":     "root",
    "password": "",          # tu contraseña de MySQL
    "database": "driven_yield1",
    "charset":  "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
    "autocommit": True,
}
# ─────────────────────────────────────────────────────────────────────────────


def get_connection():
    return pymysql.connect(**DB_CONFIG)


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
