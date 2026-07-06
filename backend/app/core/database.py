# =============================================================================
# backend/app/core/database.py
# =============================================================================
# Async SQLAlchemy engine + session factory + FastAPI dependency injection.
#
# WHY ASYNC?
#   FastAPI is built on asyncio. A synchronous DB driver (psycopg2) would
#   BLOCK the entire event loop during every query — killing concurrency.
#   asyncpg is non-blocking so thousands of requests can query the DB
#   concurrently on a single thread.
#
# CONNECTION POOL:
#   SQLAlchemy maintains a pool of persistent TCP connections.
#   Instead of reconnecting on every request, we borrow a connection
#   from the pool, use it, and return it — much faster.
# =============================================================================

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
import logging

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


# =============================================================================
# 1. DECLARATIVE BASE
# =============================================================================
# All SQLAlchemy ORM models must inherit from this Base.
# It acts as a registry — SQLAlchemy discovers tables from it for create_all().
# =============================================================================
class Base(DeclarativeBase):
    pass


# =============================================================================
# 2. ASYNC ENGINE
# =============================================================================
# The engine manages the connection pool and translates ORM operations
# into raw SQL that asyncpg sends to PostgreSQL.
#
# pool_pre_ping=True: Before lending a connection, send a cheap "SELECT 1"
# to verify it's still alive. Prevents "connection reset by peer" errors.
# =============================================================================
engine: AsyncEngine = create_async_engine(
    settings.database_url,
    echo=settings.app_debug,   # Log all SQL in debug mode
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)


# =============================================================================
# 3. SESSION FACTORY
# =============================================================================
# Creates new AsyncSession instances on demand.
# expire_on_commit=False: After commit, ORM objects stay usable without
# triggering another DB round-trip to refresh attributes.
# =============================================================================
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# =============================================================================
# 4. FASTAPI DEPENDENCY — get_db()
# =============================================================================
# Async generator used with FastAPI's Depends() system.
#
# HOW IT WORKS:
#   - FastAPI calls get_db() at the start of each request.
#   - `yield session` hands the session to the route handler.
#   - After the handler returns, execution resumes at `finally:`.
#   - The session is ALWAYS closed — even if an exception occurs.
# =============================================================================
async def get_db() -> AsyncSession:
    """Yield an async DB session, guaranteed to close after each request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# =============================================================================
# 5. DATABASE INITIALIZATION
# =============================================================================
# Called once at application startup. Creates all tables defined in ORM models
# if they don't already exist. Safe to call multiple times.
# =============================================================================
async def init_db() -> None:
    """
    Create all database tables on startup.
    Skips tables that already exist (idempotent).
    """
    logger.info("🗄️  Initializing database tables...")
    async with engine.begin() as conn:
        # Import all models so Base knows about them before create_all
        from app.models import error_cache  # noqa: F401

        await conn.run_sync(Base.metadata.create_all)
        logger.info("✅ Database tables verified/created successfully.")


async def check_db_connection() -> bool:
    """
    Health check: verify the database is reachable.
    Returns True if the connection succeeds, False otherwise.
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"❌ Database connection failed: {e}")
        return False
