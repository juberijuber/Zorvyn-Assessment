from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import CORS_ORIGINS
from app.database import init_db
from app.routers import auth, users, records, dashboard

app = FastAPI(
    title="Finance Dashboard API",
    description="""
## Finance Data Processing & Access Control API

A backend system for managing financial records with role-based access control.

### Roles
| Role | Permissions |
|---|---|
| **viewer** | View records only |
| **analyst** | View + create + update records, access dashboard analytics |
| **admin** | Full access including user management and record deletion |

### Authentication
Use `POST /api/auth/login` to get a Bearer token, then click **Authorize** above.
    """,
    version="1.0.0",
    contact={"name": "Finance API", "email": "admin@example.com"},
)

# ── CORS ──────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:5174", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup ───────────────────────────────────────────────────────────────────
@app.on_event("startup")
def startup():
    init_db()


# ── Global Error Handler ──────────────────────────────────────────────────────
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred.", "error": str(exc)},
    )


# ── Routers ───────────────────────────────────────────────────────────────────
API_PREFIX = "/api"
app.include_router(auth.router,      prefix=API_PREFIX)
app.include_router(users.router,     prefix=API_PREFIX)
app.include_router(records.router,   prefix=API_PREFIX)
app.include_router(dashboard.router, prefix=API_PREFIX)


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "Finance Dashboard API is running",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok"}
