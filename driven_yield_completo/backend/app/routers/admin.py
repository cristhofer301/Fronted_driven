# app/routers/admin.py
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from app.database import get_db
from app.security import verify_password, create_token, require_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ── Schemas ───────────────────────────────────────────────────────────────────

class AdminLoginBody(BaseModel):
    email: str
    contrasena: str

class EstadoBody(BaseModel):
    estado: str


# ── POST /api/admin/login ─────────────────────────────────────────────────────

@router.post("/login")
def admin_login(body: AdminLoginBody):
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT * FROM administrador WHERE email = %s LIMIT 1",
            (body.email,)
        )
        row = cur.fetchone()

    if not row or not verify_password(body.contrasena, row["contrasena"]):
        raise HTTPException(status_code=401, detail="Credenciales de administrador incorrectas")

    token = create_token({
        "sub":    row["id_admin"],
        "role":   "admin",
        "nombre": f"{row['nombre']} {row['apellido']}",
    })
    return {
        "token": token,
        "user": {
            "id":     row["id_admin"],
            "nombre": f"{row['nombre']} {row['apellido']}",
            "email":  row["email"],
            "role":   "admin",
        }
    }


# ── GET /api/admin/citas ──────────────────────────────────────────────────────
# Devuelve todas las citas con datos de vista_citas

@router.get("/citas")
def get_all_citas(authorization: str = Header(None)):
    require_admin(authorization)
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT
                c.id_cita       AS id,
                u.nombre        AS cliente,
                u.email,
                CONCAT(v.marca,' ',v.modelo) AS vehiculo,
                v.numero_de_placa AS placa,
                s.nombre        AS servicio,
                c.fecha,
                c.hora,
                c.notas,
                c.monto,
                c.estado,
                m.nombre        AS mecanico
            FROM cita c
            LEFT JOIN usuario   u ON c.id_usuario  = u.id_usuario
            LEFT JOIN vehiculo  v ON c.id_vehiculo = v.id_vehiculo
            LEFT JOIN servicio  s ON c.id_servicio = s.id_servicio
            LEFT JOIN mecanico  m ON c.id_mecanico = m.id_mecanico
            ORDER BY c.fecha DESC, c.hora DESC
        """)
        rows = cur.fetchall()
    # Convertir fecha a string para JSON
    for r in rows:
        if r.get("fecha"):
            r["fecha"] = str(r["fecha"])
    return rows


# ── GET /api/admin/usuarios ───────────────────────────────────────────────────

@router.get("/usuarios")
def get_usuarios(authorization: str = Header(None)):
    require_admin(authorization)
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id_usuario AS id, nombre, username, email, telefono FROM usuario ORDER BY nombre"
        )
        rows = cur.fetchall()
    # Agregar role cliente a cada uno
    for r in rows:
        r["role"] = "cliente"
    return rows


# ── PUT /api/citas/{id}/estado ────────────────────────────────────────────────
# (también accesible por admin)

@router.put("/citas/{cita_id}/estado")
def update_estado_admin(cita_id: int, body: EstadoBody, authorization: str = Header(None)):
    require_admin(authorization)
    estados_validos = {"pendiente", "confirmada", "completada", "cancelada"}
    if body.estado not in estados_validos:
        raise HTTPException(status_code=400, detail="Estado inválido")
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE cita SET estado = %s WHERE id_cita = %s",
            (body.estado, cita_id)
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Cita no encontrada")
    return {"ok": True, "estado": body.estado}


# ── DELETE /api/admin/citas/{id} ──────────────────────────────────────────────

@router.delete("/citas/{cita_id}")
def delete_cita_admin(cita_id: int, authorization: str = Header(None)):
    require_admin(authorization)
    with get_db() as conn:
        cur = conn.cursor()
        # Borrar historial primero (FK)
        cur.execute("DELETE FROM historial_cita WHERE id_cita = %s", (cita_id,))
        cur.execute("DELETE FROM cita WHERE id_cita = %s", (cita_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Cita no encontrada")
    return {"ok": True}
