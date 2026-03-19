# app/security.py
import secrets
import hashlib
from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import HTTPException, Header
from app.database import get_db

SECRET_KEY  = "driven_yield_super_secret_2026"   # cámbialo en producción
ALGORITHM   = "HS256"
TOKEN_HOURS = 72


# ── Token JWT ─────────────────────────────────────────────────────────────────

def create_token(payload: dict) -> str:
    data = payload.copy()
    data["exp"] = datetime.utcnow() + timedelta(hours=TOKEN_HOURS)
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")


# ── Contraseñas ───────────────────────────────────────────────────────────────
# La BD nueva usa texto plano (admin123 / admin1234).
# Para usuarios la BD guarda "hashed_password_X" como placeholder.
# Aceptamos ambos casos: texto plano Y SHA-256 (del SQL anterior).

def verify_password(plain: str, stored: str) -> bool:
    if plain == stored:                          # texto plano
        return True
    sha = hashlib.sha256(plain.encode()).hexdigest()
    if sha == stored:                            # SHA-256
        return True
    return False


def hash_password(plain: str) -> str:
    """Para nuevos registros guardamos SHA-256."""
    return hashlib.sha256(plain.encode()).hexdigest()


# ── Dependencia: obtener usuario actual ──────────────────────────────────────

def get_current_user(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No autenticado")
    token = authorization.split(" ", 1)[1]
    payload = decode_token(token)
    return payload   # {"sub": id, "role": "admin"|"cliente", "nombre": ...}


def require_admin(authorization: str = Header(None)):
    user = get_current_user(authorization)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acceso solo para administradores")
    return user
