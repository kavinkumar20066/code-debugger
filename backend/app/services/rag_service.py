# =============================================================================
# backend/app/services/rag_service.py
# =============================================================================
import logging
import time
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.embedding_service import embedding_service
from app.services.cache_service import cache_service
from app.services.complexity_service import complexity_service
from app.services.llm_service import llm_service
from app.schemas.response_schema import AIAnalysisResponse, ComplexityAnalysis

logger = logging.getLogger(__name__)

class RAGService:
    async def analyze_error(
        self, db: AsyncSession, code: str, error_text: str, language: str
    ) -> AIAnalysisResponse:
        start_time = time.perf_counter()

        complexity_res = complexity_service.analyze(code, language)

        # Try to use cache if embeddings are available, otherwise skip to LLM
        embedding = None
        cached = None
        
        try:
            fingerprint = embedding_service.compute_fingerprint(code, error_text)
            logger.debug(f"Fingerprint: {fingerprint}")
            embedding = embedding_service.embed_code_error(code, error_text)
            
            cached = await cache_service.find_similar(db, embedding, language)
            if cached:
                elapsed_ms = (time.perf_counter() - start_time) * 1000
                return AIAnalysisResponse(
                    solution=cached["solution"],
                    explanation=cached["complexity_explanation"] or "Cache hit: Solution found.",
                    complexity=ComplexityAnalysis(
                        time_complexity=cached["time_complexity"],
                        space_complexity=cached["space_complexity"],
                        explanation=cached["complexity_explanation"]
                    ),
                    source="cache",
                    cache_similarity=cached["similarity"],
                    cache_entry_id=cached["id"],
                    analysis_time_ms=round(elapsed_ms, 2)
                )
        except Exception as exc:
            # Embedding/model download failures or networking issues should
            # not crash the whole request. Skip cache and proceed directly to LLM.
            logger.warning(f"Embedding generation failed, skipping cache: {exc}")
            embedding = None

        solution, explanation = await llm_service.generate_solution(
            code=code,
            error_text=error_text,
            language=language,
            complexity_data={
                "time_complexity": complexity_res.time_complexity,
                "space_complexity": complexity_res.space_complexity,
                "explanation": complexity_res.explanation
            }
        )

        # If the LLM returned an "AI Unavailable" fallback, do NOT store it in cache.
        entry_id = None
        if not (isinstance(solution, str) and solution.startswith("AI Unavailable")) and embedding is not None:
            entry_id = await cache_service.store(
                db=db,
                language=language,
                code_snippet=code,
                error_text=error_text,
                solution=solution,
                embedding=embedding,
                time_complexity=complexity_res.time_complexity,
                space_complexity=complexity_res.space_complexity,
                complexity_explanation=complexity_res.explanation
            )

        elapsed_ms = (time.perf_counter() - start_time) * 1000
        return AIAnalysisResponse(
            solution=solution,
            explanation=explanation,
            complexity=ComplexityAnalysis(
                time_complexity=complexity_res.time_complexity,
                space_complexity=complexity_res.space_complexity,
                explanation=complexity_res.explanation,
                max_loop_depth=complexity_res.max_loop_depth,
                has_recursion=complexity_res.has_recursion
            ),
            source="llm" if not (isinstance(solution, str) and solution.startswith("AI Unavailable")) else "unavailable",
            cache_similarity=None,
            cache_entry_id=entry_id,
            analysis_time_ms=round(elapsed_ms, 2)
        )

rag_service = RAGService()
