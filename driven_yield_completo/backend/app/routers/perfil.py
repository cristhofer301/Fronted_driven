# app/routers/perfil.py
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.security import get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/perfil", tags=["perfil"])


class UpdatePerfilBody(BaseModel):
    nombre:       Optional[str] = None
    email:        Optional[str] = None
    telefono:     Optional[str] = None
    contrasena_actual:  Optional[str] = None
    contrasena_nueva:   Optional[str] = None


@router.get("")
def get_perfil(authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid  = payload["sub"]
    role = payload.get("role")

    with get_db() as conn:
        cur = conn.cursor()
        if role == "admin":
            cur.execute("SELECT id_admin AS id, nombre, apellido, email FROM administrador WHERE id_admin=%s", (uid,))
            row = cur.fetchone()
            row["role"] = "admin"
        else:
            cur.execute(
                "SELECT id_usuario AS id, nombre, username, email, telefono FROM usuario WHERE id_usuario=%s",
                (uid,)
            )
            row = cur.fetchone()
            row["role"] = "cliente"

            # Vehículos del usuario
            cur.execute(
                "SELECT id_vehiculo, marca, modelo, año, color, numero_de_placa FROM vehiculo WHERE id_usuario=%s",
                (uid,)
            )
            row["vehiculos"] = cur.fetchall()

            # Citas del usuario
            cur.execute("""
                SELECT c.id_cita AS id, s.nombre AS servicio, c.fecha, c.hora, c.estado, c.monto
                FROM cita c
                LEFT JOIN servicio s ON c.id_servicio = s.id_servicio
                WHERE c.id_usuario = %s
                ORDER BY c.fecha DESC
                LIMIT 10
            """, (uid,))
            citas = cur.fetchall()
            for c in citas:
                c["fecha"] = str(c["fecha"])
            row["citas"] = citas

    return row


@router.put("")
def update_perfil(body: UpdatePerfilBody, authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid = payload["sub"]

    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM usuario WHERE id_usuario = %s", (uid,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Usuario no encontrado")

        # Cambio de contraseña
        if body.contrasena_nueva:
            if not body.contrasena_actual or not verify_password(body.contrasena_actual, row["contrasena"]):
                raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")
            cur.execute(
                "UPDATE usuario SET contrasena = %s WHERE id_usuario = %s",
                (hash_password(body.contrasena_nueva), uid)
            )

        fields, values = [], []
        if body.nombre:   fields.append("nombre = %s");   values.append(body.nombre)
        if body.email:    fields.append("email = %s");    values.append(body.email)
        if body.telefono: fields.append("telefono = %s"); values.append(body.telefono)

        if fields:
            values.append(uid)
            cur.execute(f"UPDATE usuario SET {', '.join(fields)} WHERE id_usuario = %s", values)

    return {"ok": True}
