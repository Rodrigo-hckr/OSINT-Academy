from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from config import settings
from models.database import create_tables
from middlewares.auth import AuthMiddleware
from middlewares.audit import AuditMiddleware
from routes import auth, modules, quiz, lab, leaderboard
from services.seed import seed_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    await seed_db()
    yield


limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="OSINT Academy API",
    version="2.4.1",
    docs_url="/docs" if settings.environment == "development" else None,
    redoc_url=None,
    lifespan=lifespan,
)

# Rate limiting
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# Custom middlewares
app.add_middleware(AuditMiddleware)
app.add_middleware(AuthMiddleware)

# Routers
app.include_router(auth.router,        prefix="/auth",        tags=["auth"])
app.include_router(modules.router,     prefix="/modules",     tags=["modules"])
app.include_router(quiz.router,        prefix="/quiz",        tags=["quiz"])
app.include_router(lab.router,         prefix="/lab",         tags=["lab"])
app.include_router(leaderboard.router, prefix="/leaderboard", tags=["leaderboard"])


@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.4.1"}
