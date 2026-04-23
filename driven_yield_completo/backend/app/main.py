# app/main.py
# ─────────────────────────────────────────────────────────────────────────────
# Punto de entrada de la API LobriCars Pro System v2.0
#
# Cambios vs versión anterior:
#   - Healthcheck usa ping(reconnect=True) correctamente.
#   - Se agrega middleware de logging básico para auditoría.
#   - Versión actualizada a 2.0 para distinguirla del backend viejo.
# ─────────────────────────────────────────────────────────────────────────────

import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, admin, citas, servicios, perfil

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="LobriCars Pro API",
    version="2.0.0",
    description="Backend para LobriCars Pro System — gestión automotriz",
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://localhost:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Logging de requests ───────────────────────────────────────────────────────
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info("%s %s", request.method, request.url.path)
    response = await call_next(request)
    if response.status_code >= 400:
        logger.warning("%s %s → %s", request.method, request.url.path, response.status_code)
    return response

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(citas.router)
app.include_router(servicios.router)
app.include_router(perfil.router)


# ── Raíz ──────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "api": "LobriCars Pro v2.0"}


# ── Healthcheck ───────────────────────────────────────────────────────────────
@app.get("/health")
def health():
    from app.database import get_db
    try:
        with get_db() as conn:
            conn.ping(reconnect=True)   # reconnect=True evita falsos negativos
        return {"status": "ok", "db": "connected"}
    except Exception as exc:
        logger.error("Healthcheck falló: %s", exc)
        return {"status": "error", "db": str(exc)}
