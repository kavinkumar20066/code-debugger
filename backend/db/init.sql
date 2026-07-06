-- =============================================================================
-- backend/db/init.sql
-- =============================================================================
-- This script runs ONCE automatically when the PostgreSQL Docker container
-- is first created (via docker-entrypoint-initdb.d).
--
-- It does ONE critical thing: enable the pgvector extension.
--
-- WHY IS THIS NEEDED?
--   pgvector is a PostgreSQL extension that adds:
--     - A new column type:   vector(384)  — stores 384 floats
--     - A new operator:      <=>          — cosine distance
--     - Index type:          ivfflat      — fast approximate search
--
--   Without this, the `embedding vector(384)` column in our error_cache
--   table does not exist as a type, and SQLAlchemy will fail on startup.
--
-- The actual table is created by SQLAlchemy (app/models/error_cache.py)
-- when the FastAPI backend starts up.
-- =============================================================================

-- Enable pgvector (safe to run multiple times)
CREATE EXTENSION IF NOT EXISTS vector;

-- Log confirmation in Docker container output
DO $$
BEGIN
  RAISE NOTICE 'pgvector extension enabled. Version: %',
    (SELECT extversion FROM pg_extension WHERE extname = 'vector');
END
$$;
