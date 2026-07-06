# =============================================================================
# backend/Dockerfile
# =============================================================================
# Multi-stage build: "builder" installs dependencies, "runtime" runs the app.
# This pattern keeps the final image lean (no build tools in production).
# =============================================================================

# ---- Stage 1: Builder — install all Python dependencies ----
FROM python:3.11-slim AS builder

WORKDIR /app

# System build tools needed by C-extension packages:
#   - tree-sitter   compiles native .so grammar files
#   - asyncpg       has a C extension for async PostgreSQL
#   - gcc / libpq   needed for psycopg2-related packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    libpq-dev \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first — Docker caches this layer unless requirements change
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ---- Stage 2: Runtime — lean final image ----
FROM python:3.11-slim AS runtime

WORKDIR /app

# Only runtime system libraries (no build tools)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    openjdk-21-jdk-headless \
    && rm -rf /var/lib/apt/lists/*

# Non-root user for security
RUN useradd --create-home --shell /bin/bash appuser

# Copy Python packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application source
COPY --chown=appuser:appuser . .

USER appuser

EXPOSE 8000

# --reload enables hot-reload during development (remove for production)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
