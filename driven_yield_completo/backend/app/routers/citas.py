# app/routers/citas.py
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.security import get_current_user

router = APIRouter(prefix="/api/citas", tags=["citas"])


# ── Schemas ───────────────────────────────────────────────────────────────────

class CitaBody(BaseModel):
    cliente:  str
    vehiculo: str = ""
    placa:    str = ""
    marca:    str = ""
    modelo:   str = ""
    anio:     Optional[str] = None
    color:    Optional[str] = None
    servicio: str
    fecha:    str
    hora:     str
    notas:    str = ""
    monto:    float = 0

class EstadoBody(BaseModel):
    estado: str


# ── Helpers ───────────────────────────────────────────────────────────────────

def _resolve_or_create_vehiculo(conn, uid: int, body: CitaBody) -> int:
    """Busca el vehículo por placa del usuario o crea uno nuevo."""
    cur = conn.cursor()
    if body.placa:
        cur.execute(
            "SELECT id_vehiculo FROM vehiculo WHERE numero_de_placa = %s AND id_usuario = %s LIMIT 1",
            (body.placa.upper(), uid)
        )
        row = cur.fetchone()
        if row:
            return row["id_vehiculo"]
    # Crear vehículo nuevo
    cur.execute(
        """INSERT INTO vehiculo (marca, modelo, año, color, numero_de_placa, id_usuario)
           VALUES (%s, %s, %s, %s, %s, %s)""",
        (
            body.marca  or body.vehiculo.split(" ")[0],
            body.modelo or (" ".join(body.vehiculo.split(" ")[1:]) or "N/A"),
            body.anio   or "2024",
            body.color  or "N/A",
            body.placa.upper() if body.placa else "SIN-PLACA",
            uid,
        )
    )
    return cur.lastrowid


def _resolve_servicio(conn, nombre: str) -> int:
    cur = conn.cursor()
    cur.execute("SELECT id_servicio FROM servicio WHERE nombre = %s LIMIT 1", (nombre,))
    row = cur.fetchone()
    if row:
        return row["id_servicio"]
    # Si no existe, usar servicio genérico 1
    return 1


def _format_cita(row: dict) -> dict:
    if row.get("fecha"):
        row["fecha"] = str(row["fecha"])
    return row


# ── GET /api/citas ────────────────────────────────────────────────────────────

@router.get("")
def get_mis_citas(authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid = payload["sub"]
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
                c.estado
            FROM cita c
            LEFT JOIN usuario  u ON c.id_usuario  = u.id_usuario
            LEFT JOIN vehiculo v ON c.id_vehiculo = v.id_vehiculo
            LEFT JOIN servicio s ON c.id_servicio = s.id_servicio
            WHERE c.id_usuario = %s
            ORDER BY c.fecha DESC, c.hora DESC
        """, (uid,))
        rows = cur.fetchall()
    return [_format_cita(r) for r in rows]


# ── POST /api/citas ───────────────────────────────────────────────────────────

@router.post("")
def crear_cita(body: CitaBody, authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid = payload["sub"]

    with get_db() as conn:
        vid = _resolve_or_create_vehiculo(conn, uid, body)
        sid = _resolve_servicio(conn, body.servicio)

        # Mecánico disponible
        cur = conn.cursor()
        cur.execute(
            "SELECT id_mecanico FROM mecanico WHERE disponible = 1 ORDER BY RAND() LIMIT 1"
        )
        mec = cur.fetchone()
        mid = mec["id_mecanico"] if mec else 1

        cur.execute(
            """INSERT INTO cita
               (fecha, hora, notas, monto, estado, id_usuario, id_vehiculo, id_servicio, id_mecanico)
               VALUES (%s, %s, %s, %s, 'pendiente', %s, %s, %s, %s)""",
            (body.fecha, body.hora, body.notas, body.monto, uid, vid, sid, mid)
        )
        new_id = cur.lastrowid

        cur.execute("""
            SELECT
                c.id_cita AS id,
                u.nombre  AS cliente,
                CONCAT(v.marca,' ',v.modelo) AS vehiculo,
                v.numero_de_placa AS placa,
                s.nombre  AS servicio,
                c.fecha, c.hora, c.notas, c.monto, c.estado
            FROM cita c
            LEFT JOIN usuario  u ON c.id_usuario  = u.id_usuario
            LEFT JOIN vehiculo v ON c.id_vehiculo = v.id_vehiculo
            LEFT JOIN servicio s ON c.id_servicio = s.id_servicio
            WHERE c.id_cita = %s
        """, (new_id,))
        cita = cur.fetchone()

    return {"ok": True, "cita": _format_cita(cita)}


# ── PUT /api/citas/{id}/estado ────────────────────────────────────────────────

@router.put("/{cita_id}/estado")
def update_estado(cita_id: int, body: EstadoBody, authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid     = payload["sub"]
    role    = payload.get("role")

    estados_validos = {"pendiente", "confirmada", "completada", "cancelada"}
    if body.estado not in estados_validos:
        raise HTTPException(status_code=400, detail="Estado inválido")

    with get_db() as conn:
        cur = conn.cursor()
        if role == "admin":
            cur.execute(
                "UPDATE cita SET estado = %s WHERE id_cita = %s",
                (body.estado, cita_id)
            )
        else:
            # Usuario solo puede cancelar sus propias citas
            cur.execute(
                "UPDATE cita SET estado = %s WHERE id_cita = %s AND id_usuario = %s",
                (body.estado, cita_id, uid)
            )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Cita no encontrada o sin permiso")
    return {"ok": True}


# ── DELETE /api/citas/{id} ────────────────────────────────────────────────────

@router.delete("/{cita_id}")
def eliminar_cita(cita_id: int, authorization: str = Header(None)):
    payload = get_current_user(authorization)
    uid     = payload["sub"]
    role    = payload.get("role")

    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM historial_cita WHERE id_cita = %s", (cita_id,))
        if role == "admin":
            cur.execute("DELETE FROM cita WHERE id_cita = %s", (cita_id,))
        else:
            cur.execute(
                "DELETE FROM cita WHERE id_cita = %s AND id_usuario = %s",
                (cita_id, uid)
            )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Cita no encontrada o sin permiso")
    return {"ok": True}
