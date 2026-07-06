# =============================================================================
# backend/main.py
# =============================================================================
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.core.config import get_settings
from app.core.database import init_db, check_db_connection, engine
from app.routers import execute_router, analyze_router
from app.schemas.response_schema import HealthResponse

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Starting Proactive IDE Backend...")
    await init_db()
    yield
    logger.info("🛑 Shutting down backend...")
    await engine.dispose()

app = FastAPI(
    title=settings.app_title,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(execute_router, prefix="/api/v1")
app.include_router(analyze_router, prefix="/api/v1")

@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    db_ok = await check_db_connection()
    status = "healthy" if db_ok else "unhealthy"
    return HealthResponse(
        status=status,
        database=db_ok,
        version=settings.app_version,
        timestamp=datetime.now(timezone.utc)
    )
