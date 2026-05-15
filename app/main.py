# app/main.py
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional
import database as db

app = FastAPI(title="Driven Yield API")

# CORS para que Vue pueda comunicarse
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── MODELOS Pydantic ─────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    username: str
    password: str

class AdminLoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    name: str
    username: str
    email: EmailStr
    password: str
    phone: Optional[str] = ""

class AuthResponse(BaseModel):
    ok: bool
    error: Optional[str] = None
    user: Optional[dict] = None

# ─── ENDPOINTS ────────────────────────────────────────────────────────────────

@app.post("/api/auth/login", response_model=AuthResponse)
def login(req: LoginRequest):
    result = db.authenticate_user(req.username, req.password)
    if not result["ok"]:
        raise HTTPException(status_code=401, detail=result["error"])
    return result


@app.post("/api/auth/login-admin", response_model=AuthResponse)
def login_admin(req: AdminLoginRequest):
    result = db.authenticate_admin(req.email, req.password)
    if not result["ok"]:
        raise HTTPException(status_code=401, detail=result["error"])
    return result


@app.post("/api/auth/register", response_model=AuthResponse)
def register(req: RegisterRequest):
    result = db.create_user(
        nombre=req.name,
        username=req.username,
        email=req.email,
        password=req.password,
        telefono=req.phone or ""
    )
    if not result["ok"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    # Auto-login después del registro
    auth = db.authenticate_user(req.username, req.password)
    return auth


@app.get("/api/health")
def health():
    try:
        with db.get_db() as conn:
            conn.ping(reconnect=True)
        return {"status": "ok", "db": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"DB error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)