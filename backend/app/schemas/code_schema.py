# =============================================================================
# backend/app/schemas/code_schema.py
# =============================================================================
from pydantic import BaseModel, Field, field_validator
from typing import Optional

SUPPORTED_LANGUAGES = {"python", "java", "cpp", "javascript", "typescript", "c++"}

class ExecuteRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50_000)
    language: str = Field(...)

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        normalized = v.lower().strip()
        if normalized not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language '{v}'.")
        return normalized

    @field_validator("code")
    @classmethod
    def validate_code_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Code cannot be empty.")
        return v

class AnalyzeErrorRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50_000)
    # Increase allowed error text length to accommodate large stack traces
    error_text: str = Field(..., min_length=1, max_length=100_000)
    language: str = Field(...)

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        normalized = v.lower().strip()
        if normalized not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Unsupported language: {v}")
        return normalized
