# =============================================================================
# backend/app/routers/execute.py
# =============================================================================
import logging
from fastapi import APIRouter
from app.schemas.code_schema import ExecuteRequest
from app.schemas.response_schema import ExecuteResponse
from app.utils.code_runner import code_runner

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/execute", tags=["Code Execution"])

@router.post("", response_model=ExecuteResponse)
async def execute_code(request: ExecuteRequest) -> ExecuteResponse:
    logger.info(f"Executing {request.language} code...")
    result = await code_runner.execute(code=request.code, language=request.language)
    return ExecuteResponse(
        stdout=result.stdout,
        stderr=result.stderr,
        exit_code=result.exit_code,
        has_error=result.has_error,
        execution_time_ms=result.execution_ms,
        language=request.language,
    )

@router.get("/supported-languages")
async def get_supported_languages() -> dict:
    return {
        "languages": [
            {"id": "python", "label": "Python 3", "icon": "🐍"},
            {"id": "javascript", "label": "JavaScript", "icon": "🟨"},
            {"id": "typescript", "label": "TypeScript", "icon": "🔷"},
            {"id": "java", "label": "Java", "icon": "☕"},
            {"id": "cpp", "label": "C++", "icon": "⚙️"},
        ]
    }
