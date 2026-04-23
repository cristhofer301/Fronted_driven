# app/security.py
<<<<<<< refs/remotes/origin/ajustes/cris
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
=======
# ─────────────────────────────────────────────────────────────────────────────
# CORRECCIONES vs versión anterior:
#
#  [HASH-1] SHA-256 plano NO es seguro para contraseñas: no tiene sal, es
#           determinista y muy rápido → vulnerable a rainbow tables y brute-
#           force. Se reemplaza completamente por bcrypt (passlib).
#
#  [HASH-2] "texto plano == stored" permitía que cualquier contraseña guardada
#           en claro fuera aceptada sin hash alguno. Se elimina esa rama.
#
#  [HASH-3] verify_password mezclaba tres estrategias distintas (plano, SHA-256,
#           bcrypt) generando comportamiento impredecible. Ahora solo bcrypt.
#
#  [JWT-1]  datetime.utcnow() está deprecado en Python 3.12+. Se usa
#           datetime.now(timezone.utc).
#
#  [JWT-2]  El payload del token no tenía claim "iat" (issued-at); se agrega
#           para poder auditar tokens y detectar tokens muy antiguos.
#
#  [SEC-1]  SECRET_KEY hardcodeada en el fuente. Se lee primero de variable de
#           entorno LOBRICARS_SECRET; si no existe se usa el valor por defecto
#           (aceptable en desarrollo, NUNCA en producción).
#
#  [SEC-2]  get_current_user / require_admin usaban Header(None) como parámetro
#           de función normal. Eso funciona solo como dependencia FastAPI; al
#           llamarse directamente desde otro router pasando el string crudo
#           Header(None) no inyecta nada. Se convierte en funciones puras que
#           reciben el string directamente, sin depender de la DI de FastAPI.
# ─────────────────────────────────────────────────────────────────────────────
>>>>>>> local

import os
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import HTTPException

# ── Configuración ─────────────────────────────────────────────────────────────
# [SEC-1] Leer clave desde entorno; fallback para desarrollo
SECRET_KEY  = os.getenv("LOBRICARS_SECRET", "lobricars_dev_secret_CHANGE_IN_PROD_2026")
ALGORITHM   = "HS256"
TOKEN_HOURS = 72

# [HASH-1] Contexto bcrypt — el único algoritmo seguro para contraseñas
_pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ── Contraseñas ───────────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    """
    Genera un hash bcrypt con sal aleatoria.
    Cada llamada produce un hash distinto incluso para la misma contraseña.
    """
    return _pwd_ctx.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    """
    Verifica plain contra un hash bcrypt almacenado.
    [HASH-2][HASH-3] Solo bcrypt. Sin ramas de texto plano ni SHA-256.

    NOTA DE MIGRACIÓN: si tu BD tiene contraseñas en SHA-256 o texto plano,
    debes hacer una migración de datos (ver README). Esta función NO acepta
    esos formatos antiguos intencionalmente.
    """
    try:
        return _pwd_ctx.verify(plain, hashed)
    except Exception:
        # passlib lanza si el hash tiene formato desconocido
        return False


# ── Tokens JWT ────────────────────────────────────────────────────────────────

def create_token(payload: dict) -> str:
    """
    Crea un JWT firmado con HS256.
    Agrega 'exp' e 'iat' automáticamente.
    """
    now  = datetime.now(timezone.utc)          # [JWT-1] timezone-aware
    data = payload.copy()
    data["iat"] = now                           # [JWT-2] issued-at
    data["exp"] = now + timedelta(hours=TOKEN_HOURS)
    return jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    """
    Decodifica y valida un JWT. Lanza HTTP 401 si es inválido o expirado.
    """
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")


<<<<<<< refs/remotes/origin/ajustes/cris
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
=======
# ── Helpers de autorización ───────────────────────────────────────────────────
# [SEC-2] Funciones puras: reciben el header como string, no como dependencia
#         FastAPI. Los routers las llaman pasando el valor del Header directamente.

def get_current_user(authorization: str | None) -> dict:
    """
    Extrae y valida el Bearer token del header Authorization.
    Retorna el payload: {"sub": id, "role": "admin"|"cliente", "nombre": ...}
    """
>>>>>>> local
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No autenticado")
    token   = authorization.split(" ", 1)[1].strip()
    payload = decode_token(token)
    # Validar que el payload tenga los campos mínimos esperados
    if "sub" not in payload or "role" not in payload:
        raise HTTPException(status_code=401, detail="Token malformado")
    return payload


def require_admin(authorization: str | None) -> dict:
    """
    Como get_current_user pero además exige role == 'admin'.
    """
    user = get_current_user(authorization)
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acceso solo para administradores")
    return user
