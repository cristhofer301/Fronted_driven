# app/security.py
# ─────────────────────────────────────────────────────────────────────────────
# CORRECCIONES vs versión anterior:
#
#  [HASH-1] SHA-256 plano NO es seguro para contraseñas: no tiene sal, es
#           determinista y muy rápido → vulnerable a rainbow tables y brute-
#           force. Se reemplaza completamente por bcrypt.
#
#  [HASH-2] "texto plano == stored" permitía que cualquier contraseña guardada
#           en claro fuera aceptada sin hash alguno. Se elimina esa rama.
#
#  [HASH-3] verify_password mezclaba tres estrategias distintas (plano, SHA-256,
#           bcrypt) generando comportamiento impredecible. Ahora solo bcrypt.
#
#  [HASH-4] passlib está abandonado y es incompatible con bcrypt 4.x+ en
#           Python 3.12+. Se reemplaza por bcrypt directamente.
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

import os
import bcrypt
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from fastapi import HTTPException

# ── Configuración ─────────────────────────────────────────────────────────────
# [SEC-1] Leer clave desde entorno; fallback para desarrollo
SECRET_KEY  = os.getenv("LOBRICARS_SECRET", "lobricars_dev_secret_CHANGE_IN_PROD_2026")
ALGORITHM   = "HS256"
TOKEN_HOURS = 72


# ── Contraseñas ───────────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    """
    Genera un hash bcrypt con sal aleatoria.
    Cada llamada produce un hash distinto incluso para la misma contraseña.
    """
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    """
    Verifica plain contra un hash bcrypt almacenado.
    [HASH-2][HASH-3] Solo bcrypt. Sin ramas de texto plano ni SHA-256.

    NOTA DE MIGRACIÓN: si tu BD tiene contraseñas en SHA-256 o texto plano,
    debes hacer una migración de datos (ver README). Esta función NO acepta
    esos formatos antiguos intencionalmente.
    """
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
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


# ── Helpers de autorización ───────────────────────────────────────────────────
# [SEC-2] Funciones puras: reciben el header como string, no como dependencia
#         FastAPI. Los routers las llaman pasando el valor del Header directamente.

def get_current_user(authorization: str | None) -> dict:
    """
    Extrae y valida el Bearer token del header Authorization.
    Retorna el payload: {"sub": id, "role": "admin"|"cliente", "nombre": ...}
    """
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