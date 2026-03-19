# app/routers/auth.py
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel, EmailStr
from app.database import get_db
from app.security import verify_password, hash_password, create_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["auth"])


# ── Schemas ───────────────────────────────────────────────────────────────────

class LoginBody(BaseModel):
    username: str
    contrasena: str

class RegisterBody(BaseModel):
    nombre: str
    username: str
    email: str
    contrasena: str
    telefono: str = ""


# ── Helpers ───────────────────────────────────────────────────────────────────

def _user_response(row: dict, token: str) -> dict:
    return {
        "token": token,
        "user": {
            "id":       row["id_usuario"],
            "nombre":   row["nombre"],
            "username": row["username"],
            "email":    row["email"],
            "telefono": row.get("telefono", ""),
            "role":     "cliente",
        }
    }


# ── POST /api/auth/login ──────────────────────────────────────────────────────

@router.post("/login")
def login(body: LoginBody):
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM usuario WHERE username = %s OR email = %s LIMIT 1",
            (body.username, body.username)
        )
        row = cur.fetchone()

    if not row or not verify_password(body.contrasena, row["contrasena"]):
        raise HTTPException(status_code=401, detail="Usuario o contraseña incorrectos")

    token = create_token({"sub": row["id_usuario"], "role": "cliente", "nombre": row["nombre"]})
    return _user_response(row, token)


# ── POST /api/auth/register ───────────────────────────────────────────────────

@router.post("/register")
def register(body: RegisterBody):
    with get_db() as conn:
        cur = conn.cursor()

        # Verificar duplicados
        cur.execute(
            "SELECT id_usuario FROM usuario WHERE username = %s OR email = %s LIMIT 1",
            (body.username, body.email)
        )
        if cur.fetchone():
            raise HTTPException(status_code=400, detail="El usuario o email ya existe")

        hashed = hash_password(body.contrasena)
        cur.execute(
            """INSERT INTO usuario (nombre, username, email, telefono, contrasena)
               VALUES (%s, %s, %s, %s, %s)""",
            (body.nombre, body.username, body.email, body.telefono, hashed)
        )
        new_id = cur.lastrowid

        cur.execute("SELECT * FROM usuario WHERE id_usuario = %s", (new_id,))
        row = cur.fetchone()

    token = create_token({"sub": row["id_usuario"], "role": "cliente", "nombre": row["nombre"]})
    return _user_response(row, token)


# ── GET /api/auth/me ──────────────────────────────────────────────────────────

@router.get("/me")
def me(authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid = payload["sub"]
    role = payload.get("role", "cliente")

    with get_db() as conn:
        cur = conn.cursor()
        if role == "admin":
            cur.execute("SELECT * FROM administrador WHERE id_admin = %s", (uid,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Admin no encontrado")
            return {
                "id":      row["id_admin"],
                "nombre":  row["nombre"],
                "email":   row["email"],
                "role":    "admin",
            }
        else:
            cur.execute("SELECT * FROM usuario WHERE id_usuario = %s", (uid,))
            row = cur.fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Usuario no encontrado")
            return {
                "id":       row["id_usuario"],
                "nombre":   row["nombre"],
                "username": row["username"],
                "email":    row["email"],
                "telefono": row.get("telefono", ""),
                "role":     "cliente",
            }


# ── POST /api/auth/logout ─────────────────────────────────────────────────────

@router.post("/logout")
def logout():
    # JWT es stateless — basta con que el cliente elimine el token
    return {"ok": True}
