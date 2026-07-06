# =============================================================================
# backend/app/services/cache_service.py        — Phase 4: Semantic Cache
# =============================================================================
# PostgreSQL + pgvector semantic cache: read (similarity search) + write.
#
# THE CORE QUERY — How pgvector similarity search works:
#
#   SELECT *, 1 - (embedding <=> :query_vector) AS similarity
#   FROM error_cache
#   WHERE language = :lang
#   ORDER BY embedding <=> :query_vector
#   LIMIT 1;
#
#   `<=>` is the pgvector COSINE DISTANCE operator.
#   Cosine distance = 1 - cosine_similarity
#   So to get similarity: 1 - (embedding <=> query) = cosine_similarity
#
#   We want similarity >= 0.95, which means distance <= 0.05
#   ORDER BY distance ASC → closest (most similar) vector first.
#
# WHY COSINE SIMILARITY OVER EUCLIDEAN (L2)?
#   Cosine measures the ANGLE between vectors, not their magnitude.
#   For embeddings, two texts with the same meaning but different lengths
#   produce vectors pointing in the same direction → high cosine similarity.
#   L2 distance would unfairly penalize longer code snippets.
# =============================================================================

import logging
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


class CacheService:
    """
    Handles all pgvector database operations:
      - find_similar(): Semantic similarity search (cache lookup)
      - store():        Save new error/solution pairs to the cache
      - increment_hits(): Update hit counter when cached entry is served
      - get_cache_stats(): Aggregate metrics for monitoring
    """

    async def find_similar(
        self,
        db: AsyncSession,
        query_embedding: list[float],
        language: str,
        threshold: Optional[float] = None,
    ) -> Optional[dict]:
        """
        Search the error_cache table for a semantically similar entry.

        Uses pgvector's `<=>` cosine distance operator with the IVFFLAT
        approximate nearest-neighbor index for fast retrieval.

        Args:
            db:              SQLAlchemy async session.
            query_embedding: 384-dim vector of the incoming error.
            language:        Filter results to this programming language.
            threshold:       Min similarity to accept (default: from config).

        Returns:
            Dict with matched cache entry and similarity score, or None.
        """
        similarity_threshold = threshold or settings.similarity_threshold
        max_distance = 1.0 - similarity_threshold

        # Format embedding as PostgreSQL vector literal: '[0.1, 0.2, ...]'
        vector_literal = "[" + ",".join(str(v) for v in query_embedding) + "]"

        # Raw SQL because pgvector's `<=>` has no native SQLAlchemy ORM equivalent
        sql = text("""
            SELECT
                id,
                language,
                code_snippet,
                error_text,
                solution,
                time_complexity,
                space_complexity,
                complexity_explanation,
                hit_count,
                created_at,
                last_accessed,
                1 - (embedding <=> CAST(:vector AS vector)) AS similarity
            FROM error_cache
            WHERE
                language = :language
                AND (embedding <=> CAST(:vector AS vector)) < :max_distance
            ORDER BY embedding <=> CAST(:vector AS vector) ASC
            LIMIT 1
        """)

        try:
            result = await db.execute(
                sql,
                {
                    "vector": vector_literal,
                    "language": language,
                    "max_distance": max_distance,
                },
            )
            row = result.mappings().first()

            if row is None:
                logger.info(
                    f"🔍 Cache MISS — no entry with similarity >= {similarity_threshold} "
                    f"for language={language}"
                )
                return None

            similarity = float(row["similarity"])
            logger.info(
                f"✅ Cache HIT — similarity={similarity:.4f} "
                f"(threshold={similarity_threshold}) entry_id={row['id']}"
            )

            # Update last_accessed and hit_count
            await self.increment_hits(db, str(row["id"]))

            return {
                "id": str(row["id"]),
                "solution": row["solution"],
                "time_complexity": row["time_complexity"] or "O(?)",
                "space_complexity": row["space_complexity"] or "O(?)",
                "complexity_explanation": row["complexity_explanation"] or "",
                "similarity": similarity,
                "hit_count": row["hit_count"],
            }

        except Exception as e:
            logger.error(f"❌ Cache lookup failed: {e}")
            return None   # Graceful degradation → proceed to LLM

    async def store(
        self,
        db: AsyncSession,
        language: str,
        code_snippet: str,
        error_text: str,
        solution: str,
        embedding: list[float],
        time_complexity: str = "O(?)",
        space_complexity: str = "O(?)",
        complexity_explanation: str = "",
    ) -> Optional[str]:
        """
        Save a new error/solution pair to the cache.

        Called after a cache MISS when the LLM has generated a fresh solution.
        The next similar error will be served from cache (no LLM cost).

        Returns:
            UUID string of the newly created cache entry, or None on failure.
        """
        vector_literal = "[" + ",".join(str(v) for v in embedding) + "]"

        try:
            entry_id = str(uuid.uuid4())

            sql = text("""
                INSERT INTO error_cache (
                    id, language, code_snippet, error_text, solution,
                    embedding, time_complexity, space_complexity,
                    complexity_explanation, hit_count, created_at, last_accessed
                ) VALUES (
                    :id, :language, :code_snippet, :error_text, :solution,
                    CAST(:embedding AS vector), :time_complexity, :space_complexity,
                    :complexity_explanation, 0, NOW(), NOW()
                )
                ON CONFLICT (id) DO NOTHING
            """)

            await db.execute(
                sql,
                {
                    "id": entry_id,
                    "language": language,
                    "code_snippet": code_snippet,
                    "error_text": error_text,
                    "solution": solution,
                    "embedding": vector_literal,
                    "time_complexity": time_complexity,
                    "space_complexity": space_complexity,
                    "complexity_explanation": complexity_explanation,
                },
            )
            await db.commit()

            logger.info(f"💾 Stored new cache entry: id={entry_id}, language={language}")
            return entry_id

        except Exception as e:
            await db.rollback()
            logger.error(f"❌ Failed to store cache entry: {e}")
            return None

    async def increment_hits(self, db: AsyncSession, entry_id: str) -> None:
        """
        Increment hit_count and update last_accessed for a cache entry.
        Fire-and-forget: does not block the main response.
        """
        try:
            sql = text("""
                UPDATE error_cache
                SET
                    hit_count = hit_count + 1,
                    last_accessed = NOW()
                WHERE id = CAST(:id AS uuid)
            """)
            await db.execute(sql, {"id": entry_id})
            await db.commit()
        except Exception as e:
            logger.warning(f"⚠️  Failed to increment hit count for {entry_id}: {e}")

    async def get_cache_stats(self, db: AsyncSession) -> dict:
        """
        Return aggregate statistics about the cache.
        Useful for debugging and monitoring.
        """
        try:
            sql = text("""
                SELECT
                    COUNT(*)                    AS total_entries,
                    SUM(hit_count)              AS total_hits,
                    AVG(hit_count)              AS avg_hits_per_entry,
                    COUNT(DISTINCT language)    AS unique_languages,
                    MAX(created_at)             AS latest_entry
                FROM error_cache
            """)
            result = await db.execute(sql)
            row = result.mappings().first()
            return dict(row) if row else {}
        except Exception as e:
            logger.error(f"Failed to get cache stats: {e}")
            return {}


# Module-level singleton
cache_service = CacheService()
