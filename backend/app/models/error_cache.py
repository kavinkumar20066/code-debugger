# =============================================================================
# backend/app/models/error_cache.py        — Phase 2: Database Schema
# =============================================================================
# The SQLAlchemy ORM model for the `error_cache` table.
#
# THIS IS THE MOST IMPORTANT TABLE IN THE PROJECT.
#
# What each row stores:
#   → A "known problem + solution" pair the AI has already solved.
#   → When a new error arrives, we embed it and search this table.
#   → If we find a row with cosine similarity >= 0.95 → Cache HIT.
#   → This is the "Cache-First" in Cache-First RAG.
#
# The magic column is `embedding` — a 384-dimensional vector of floats.
# pgvector stores it efficiently and can search millions of vectors using
# approximate nearest-neighbor (ANN) indexing (IVFFLAT algorithm).
#
# ROW LIFECYCLE:
#   1. User submits code + error → Cache MISS (first time ever)
#   2. LLM generates solution
#   3. We store: code, error, solution, embedding → creates this row
#   4. Next similar error → Cache HIT, row.hit_count += 1
# =============================================================================

from datetime import datetime, timezone
import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Integer,
    Float,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from app.core.database import Base
from app.core.config import get_settings

settings = get_settings()


class ErrorCache(Base):
    """
    Stores code errors, AI-generated solutions, and vector embeddings
    for semantic similarity search.

    Table: error_cache

    Columns:
      id               — UUID primary key
      language         — Programming language (python, java, etc.)
      code_snippet     — The buggy code submitted by the user
      error_text       — The exception/error message that was raised
      solution         — AI-generated fix (Markdown formatted)
      time_complexity  — Big-O time complexity from AST (e.g., "O(N²)")
      space_complexity — Big-O space complexity (e.g., "O(1)")
      complexity_explanation — Human-readable complexity explanation
      embedding        — 384-dim vector of code+error (the semantic fingerprint)
      hit_count        — Times this cached answer has been served
      created_at       — When this entry was first stored
      last_accessed    — When this entry was last retrieved
    """

    __tablename__ = "error_cache"

    # -------------------------------------------------------------------------
    # Primary Key
    # -------------------------------------------------------------------------
    # UUID over auto-increment int because:
    #   1. No collision risk when merging data from multiple environments
    #   2. Can be generated client-side without a DB round-trip
    #   3. Doesn't leak sequential row counts to the client
    # -------------------------------------------------------------------------
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        index=True,
    )

    # -------------------------------------------------------------------------
    # Code & Error Context
    # -------------------------------------------------------------------------
    language = Column(
        String(50),
        nullable=False,
        index=True,
        comment="Programming language: python, java, cpp, javascript, etc.",
    )

    code_snippet = Column(
        Text,
        nullable=False,
        comment="The original buggy code submitted by the user",
    )

    error_text = Column(
        Text,
        nullable=False,
        comment="The exception/error message that was raised during execution",
    )

    # -------------------------------------------------------------------------
    # AI-Generated Solution
    # -------------------------------------------------------------------------
    solution = Column(
        Text,
        nullable=False,
        comment="AI-generated fix with explanation (Markdown formatted)",
    )

    # -------------------------------------------------------------------------
    # Complexity Analysis (from Tree-sitter AST)
    # -------------------------------------------------------------------------
    time_complexity = Column(
        String(50),
        nullable=True,
        comment="Estimated Big-O time complexity, e.g. O(N^2)",
    )

    space_complexity = Column(
        String(50),
        nullable=True,
        comment="Estimated Big-O space complexity, e.g. O(N)",
    )

    complexity_explanation = Column(
        Text,
        nullable=True,
        comment="Human-readable explanation of the complexity analysis",
    )

    # -------------------------------------------------------------------------
    # THE VECTOR EMBEDDING — The Core of Semantic Caching
    # -------------------------------------------------------------------------
    # Vector(384) stores exactly 384 float32 values — the output of
    # all-MiniLM-L6-v2 when encoding the combined (code + error) text.
    #
    # 384 MUST match EMBEDDING_DIMENSION in config.py.
    # Changing this requires dropping and recreating the table.
    # -------------------------------------------------------------------------
    embedding = Column(
        Vector(settings.embedding_dimension),
        nullable=False,
        comment=f"{settings.embedding_dimension}-dim vector embedding of code+error",
    )

    # -------------------------------------------------------------------------
    # Cache Performance Metadata
    # -------------------------------------------------------------------------
    hit_count = Column(
        Integer,
        default=0,
        nullable=False,
        comment="Number of times this cached solution has been served",
    )

    similarity_score = Column(
        Float,
        nullable=True,
        comment="Cosine similarity of the query that originally created this entry",
    )

    # -------------------------------------------------------------------------
    # Timestamps
    # -------------------------------------------------------------------------
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    last_accessed = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=True,
    )

    # =========================================================================
    # TABLE ARGUMENTS — Performance Indexes
    # =========================================================================
    __table_args__ = (
        # -----------------------------------------------------------------------
        # IVFFLAT Index on the embedding vector column
        # -----------------------------------------------------------------------
        # Without this, every similarity search is O(N) — scans ALL rows.
        #
        # With IVFFLAT (Inverted File with Flat quantization):
        #   - Vector space is partitioned into `lists` clusters
        #   - A query only searches `probes` nearby clusters
        #   - Result: ~100x faster at the cost of slight accuracy loss (ANN)
        #
        # lists=100  → good for < 1 million rows
        # probes=10  → check 10% of clusters (balance speed vs. recall)
        #
        # `vector_cosine_ops` → use cosine distance (matches `<=>` operator)
        # -----------------------------------------------------------------------
        Index(
            "ix_error_cache_embedding_ivfflat",
            "embedding",
            postgresql_using="ivfflat",
            postgresql_with={"lists": 100},
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
        # Composite index for filtering by language before vector search
        Index("ix_error_cache_language_created", "language", "created_at"),
    )

    def __repr__(self) -> str:
        return (
            f"<ErrorCache id={self.id} "
            f"language={self.language!r} "
            f"hit_count={self.hit_count}>"
        )

    def to_dict(self) -> dict:
        """Serialize to a plain dict (excludes the raw embedding vector)."""
        return {
            "id": str(self.id),
            "language": self.language,
            "code_snippet": self.code_snippet,
            "error_text": self.error_text,
            "solution": self.solution,
            "time_complexity": self.time_complexity,
            "space_complexity": self.space_complexity,
            "complexity_explanation": self.complexity_explanation,
            "hit_count": self.hit_count,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_accessed": self.last_accessed.isoformat() if self.last_accessed else None,
        }
