# app/security.py
import hashlib
from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import HTTPException, Header

# Intentar usar bcrypt si está disponible (recomendado para nuevos registros)
try:
    import bcrypt
    BCRYPT_AVAILABLE = True
except ImportError:
    BCRYPT_AVAILABLE = False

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
# Soporta múltiples formatos almacenados en la BD:
#   1. bcrypt  → empieza con "$2b$" o "$2a$"
#   2. SHA-256 → string hexadecimal de 64 caracteres
#   3. Texto plano → cualquier otro valor (ej: admins creados manualmente)

def verify_password(plain: str, stored: str) -> bool:
    if not plain or not stored:
        return False

    stored = stored.strip()

    # 1. bcrypt
    if stored.startswith(("$2b$", "$2a$", "$2y$")):
        if BCRYPT_AVAILABLE:
            try:
                return bcrypt.checkpw(plain.encode("utf-8"), stored.encode("utf-8"))
            except Exception:
                return False
        # Si bcrypt no está instalado, no podemos verificar — avisar en consola
        print("[security] ADVERTENCIA: contraseña bcrypt en BD pero bcrypt no instalado.")
        print("[security] Ejecuta: pip install bcrypt")
        return False

    # 2. SHA-256 (hex de 64 chars)
    if len(stored) == 64 and all(c in "0123456789abcdef" for c in stored.lower()):
        sha = hashlib.sha256(plain.encode("utf-8")).hexdigest()
        return sha == stored.lower()

    # 3. Texto plano (admins creados directamente en la BD)
    return plain == stored


def hash_password(plain: str) -> str:
    """
    Para nuevos registros: usa bcrypt si está disponible, si no SHA-256.
    Ejecuta `pip install bcrypt` para mayor seguridad.
    """
    if BCRYPT_AVAILABLE:
        hashed = bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt())
        return hashed.decode("utf-8")
    # Fallback a SHA-256
    return hashlib.sha256(plain.encode("utf-8")).hexdigest()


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
