# Backend — Driven Yield API

## Estructura
```
backend/
├── app/
│   ├── main.py          ← FastAPI + CORS
│   ├── database.py      ← Conexión MySQL
│   ├── security.py      ← JWT + contraseñas
│   └── routers/
│       ├── auth.py      ← /api/auth/login, register, me, logout
│       ├── admin.py     ← /api/admin/login, citas, usuarios
│       ├── citas.py     ← /api/citas (CRUD)
│       ├── servicios.py ← /api/servicios
│       └── perfil.py    ← /api/perfil
├── requirements.txt
└── run.py
```

---

## Paso 1 — Importa la base de datos en MySQL

Abre MySQL Workbench o phpMyAdmin y ejecuta el archivo `driven_yield1__2_.sql`.
Asegúrate de que la BD se llame `driven_yield1`.

---

## Paso 2 — Configura la conexión

Abre `app/database.py` y ajusta:
```python
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",          # ← tu contraseña de MySQL
    "database": "driven_yield1",
    ...
}
```

---

## Paso 3 — Instala dependencias Python

```bash
cd backend
pip install -r requirements.txt
```

---

## Paso 4 — Levanta el backend

```bash
python run.py
```

Verás:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

Prueba que todo funciona: http://localhost:8000/health  
Debe responder: `{"status":"ok","db":"connected"}`

---

## Paso 5 — Levanta el frontend

```bash
cd FRONTED_DRIVEN   (o como se llame tu carpeta Vue)
npm install
npm run dev
```

Abre: http://localhost:5173

---

## Credenciales de prueba

### Administrador
| Campo | Valor |
|---|---|
| Email | `admin@driven.com` |
| Contraseña | `admin123` |

| Campo | Valor |
|---|---|
| Email | `soporte@driven.com` |
| Contraseña | `admin1234` |

### Clientes (login con username)
| Usuario | Contraseña |
|---|---|
| `ana.garcia` | `hashed_password_1` |
| `pedro.lopez` | `hashed_password_2` |
| `maria.torres` | `hashed_password_3` |

> Los clientes tienen contraseñas de placeholder. Puedes registrar un usuario nuevo
> desde la pantalla de login y usarlo normalmente.

---

## Endpoints disponibles

| Método | Ruta | Descripción |
|---|---|---|
| POST | /api/auth/login | Login de cliente |
| POST | /api/auth/register | Registro de cliente |
| GET  | /api/auth/me | Usuario actual |
| POST | /api/auth/logout | Logout |
| POST | /api/admin/login | Login de admin |
| GET  | /api/admin/citas | Todas las citas (admin) |
| GET  | /api/admin/usuarios | Lista de usuarios (admin) |
| PUT  | /api/admin/citas/{id}/estado | Cambiar estado (admin) |
| DELETE | /api/admin/citas/{id} | Eliminar cita (admin) |
| GET  | /api/citas | Mis citas (cliente) |
| POST | /api/citas | Crear cita |
| PUT  | /api/citas/{id}/estado | Actualizar estado |
| DELETE | /api/citas/{id} | Eliminar cita |
| GET  | /api/servicios | Catálogo de servicios |
| GET  | /api/perfil | Mi perfil |
| PUT  | /api/perfil | Actualizar perfil |

Documentación interactiva (Swagger): http://localhost:8000/docs
