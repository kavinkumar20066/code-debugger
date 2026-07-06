# =============================================================================
# backend/app/schemas/response_schema.py
# =============================================================================
from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

class ExecuteResponse(BaseModel):
    stdout: str = Field(default="")
    stderr: str = Field(default="")
    exit_code: int = Field(...)
    has_error: bool = Field(...)
    execution_time_ms: float = Field(...)
    language: str = Field(...)

class ComplexityAnalysis(BaseModel):
    time_complexity: str = Field(default="O(?)")
    space_complexity: str = Field(default="O(?)")
    explanation: str = Field(default="")
    max_loop_depth: int = Field(default=0)
    has_recursion: bool = Field(default=False)

class AIAnalysisResponse(BaseModel):
    solution: str = Field(...)
    explanation: str = Field(...)
    complexity: ComplexityAnalysis = Field(...)
    source: Literal["cache", "llm", "unavailable"] = Field(...)
    cache_similarity: Optional[float] = Field(default=None)
    cache_entry_id: Optional[str] = Field(default=None)
    analysis_time_ms: float = Field(default=0.0)

class HealthResponse(BaseModel):
    status: Literal["healthy", "degraded", "unhealthy"]
    database: bool
    version: str
    timestamp: datetime
