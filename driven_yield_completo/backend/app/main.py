# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, admin, citas, servicios, perfil

app = FastAPI(
    title="Driven Yield API",
    version="1.0.0",
    description="Backend para driven_yield1 — LobriCars Pro System",
)

# ── CORS: permite que Vue (localhost:5173) llame a este API ───────────────────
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

# ── Registrar routers ─────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(citas.router)
app.include_router(servicios.router)
app.include_router(perfil.router)


@app.get("/")
def root():
    return {"status": "ok", "api": "Driven Yield v1.0"}


@app.get("/health")
def health():
    from app.database import get_db
    try:
        with get_db() as conn:
            conn.ping()
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        return {"status": "error", "db": str(e)}
