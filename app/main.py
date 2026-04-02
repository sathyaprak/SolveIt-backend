from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import connect_db, close_db, get_db
from app.api.routes import router
from app.middlewares.auth_middleware import LoggingMiddleware, RateLimitMiddleware
from app.repositories.user_repo import UserRepository
settings = get_settings()


# ── Lifespan (startup / shutdown) ─────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_db()
    db = get_db()
    await UserRepository(db).ensure_indexes()
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION} started")
    yield
    # Shutdown
    await close_db()


# ── App factory ───────────────────────────────────────────────────────────────
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
        lifespan=lifespan,
    )

    # CORS
    configured_origins = [
        origin.strip()
        for origin in settings.FRONTEND_URL.split(",")
        if origin.strip()
    ]
    default_local_origins = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://192.168.29.22:3000",
    ]
    allow_origins = configured_origins or default_local_origins

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Custom middleware
    app.add_middleware(LoggingMiddleware)
    app.add_middleware(RateLimitMiddleware, max_requests=100, window_seconds=60)

    # Routes
    app.include_router(router)

    # Health check
    @app.get("/api/health", tags=["Health"])
    async def health():
        return {"status": "ok", "version": settings.APP_VERSION}

    return app


app = create_app()
