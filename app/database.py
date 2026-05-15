# app/database.py
# ─────────────────────────────────────────────────────────────────────────────
# Conexión a MySQL con PyMySQL + funciones de autenticación
# ─────────────────────────────────────────────────────────────────────────────
import pymysql
import pymysql.cursors
from contextlib import contextmanager
import bcrypt
from typing import Optional, Dict, Any

DB_CONFIG = {
    "host":            "localhost",
    "port":            3306,
    "user":            "root",
    "password":        "",           # <-- PON TU CONTRASEÑA AQUÍ
    "database":        "driven_yield1",
    "charset":         "utf8mb4",
    "cursorclass":     pymysql.cursors.DictCursor,
    "autocommit":      True,
    "connect_timeout": 10,
}


def get_connection() -> pymysql.connections.Connection:
    return pymysql.connect(**DB_CONFIG)


@contextmanager
def get_db():
    """
    Context manager que garantiza cierre de conexión.
    """
    conn = get_connection()
    try:
        yield conn
    except Exception:
        conn.rollback()  # ← ROLLBACK en caso de error
        raise
    finally:
        conn.close()


# ═════════════════════════════════════════════════════════════════════════════
# FUNCIONES DE AUTENTICACIÓN
# ═════════════════════════════════════════════════════════════════════════════

def hash_password(plain: str) -> str:
    """Hashea una contraseña con bcrypt."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    """Verifica una contraseña contra su hash."""
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def get_user_by_username(username: str) -> Optional[Dict[str, Any]]:
    """Busca un usuario por nombre de usuario."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, nombre, username, email, password_hash, rol, telefono, activo "
                "FROM usuarios WHERE username = %s LIMIT 1",
                (username,)
            )
            return cur.fetchone()


def get_user_by_email(email: str) -> Optional[Dict[str, Any]]:
    """Busca un usuario por email."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, nombre, username, email, password_hash, rol, telefono, activo "
                "FROM usuarios WHERE email = %s LIMIT 1",
                (email,)
            )
            return cur.fetchone()


def create_user(nombre: str, username: str, email: str, password: str, telefono: str = "") -> Dict[str, Any]:
    """Crea un nuevo usuario. Retorna {ok: bool, error: str|None, user_id: int|None}."""
    # Verificar duplicados
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM usuarios WHERE username = %s OR email = %s LIMIT 1", (username, email))
            if cur.fetchone():
                return {"ok": False, "error": "El usuario o email ya existe", "user_id": None}
            
            hashed = hash_password(password)
            cur.execute(
                "INSERT INTO usuarios (nombre, username, email, password_hash, telefono, rol, activo) "
                "VALUES (%s, %s, %s, %s, %s, 'cliente', 1)",
                (nombre, username, email, hashed, telefono)
            )
            return {"ok": True, "error": None, "user_id": cur.lastrowid}


def authenticate_user(username: str, password: str) -> Dict[str, Any]:
    """
    Autentica un usuario por username + password.
    Retorna: {ok: bool, error: str|None, user: dict|None}
    """
    user = get_user_by_username(username)
    if not user:
        return {"ok": False, "error": "Usuario no encontrado", "user": None}
    
    if not user.get("activo"):
        return {"ok": False, "error": "Cuenta desactivada", "user": None}
    
    if not verify_password(password, user["password_hash"]):
        return {"ok": False, "error": "Contraseña incorrecta", "user": None}
    
    # No enviar el hash al frontend
    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    return {"ok": True, "error": None, "user": safe_user}


def authenticate_admin(email: str, password: str) -> Dict[str, Any]:
    """
    Autentica un administrador por email + password.
    """
    user = get_user_by_email(email)
    if not user:
        return {"ok": False, "error": "Administrador no encontrado", "user": None}
    
    if user.get("rol") != "admin":
        return {"ok": False, "error": "No tienes permisos de administrador", "user": None}
    
    if not user.get("activo"):
        return {"ok": False, "error": "Cuenta desactivada", "user": None}
    
    if not verify_password(password, user["password_hash"]):
        return {"ok": False, "error": "Contraseña incorrecta", "user": None}
    
    safe_user = {k: v for k, v in user.items() if k != "password_hash"}
    return {"ok": True, "error": None, "user": safe_user}