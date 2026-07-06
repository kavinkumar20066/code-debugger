# =============================================================================
# backend/app/routers/analyze.py
# =============================================================================
import logging
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.schemas.code_schema import AnalyzeErrorRequest
from app.schemas.response_schema import AIAnalysisResponse
from app.services.rag_service import rag_service
from app.services.cache_service import cache_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/analyze-error", tags=["AI Analysis"])

@router.post("", response_model=AIAnalysisResponse)
async def analyze_error(
    request: AnalyzeErrorRequest, db: AsyncSession = Depends(get_db)
) -> AIAnalysisResponse:
    logger.info(f"Analyzing {request.language} error...")
    return await rag_service.analyze_error(
        db=db,
        code=request.code,
        error_text=request.error_text,
        language=request.language
    )

@router.get("/cache/stats")
async def get_cache_statistics(db: AsyncSession = Depends(get_db)) -> dict:
    stats = await cache_service.get_cache_stats(db)
    return {"cache_stats": stats}
