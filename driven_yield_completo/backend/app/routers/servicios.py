# app/routers/servicios.py
from fastapi import APIRouter, Header
from app.database import get_db

router = APIRouter(prefix="/api/servicios", tags=["servicios"])

@router.get("")
def get_servicios():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT id_servicio AS id, nombre, categoria, precio, duracion, descripcion, imagen "
            "FROM servicio WHERE activo = 1 ORDER BY categoria, nombre"
        )
        rows = cur.fetchall()
    return rows
