"""Pydantic request/response models."""

from typing import Optional

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Request model for the /ask endpoint."""

    question: str = Field(..., min_length=1, description="The IT question to ask")
    context: Optional[str] = Field(None, description="Additional context (OS, error message, ticket info)")
    category: Optional[str] = Field(None, description="Category: network, email, hardware, etc.")


class AskResponse(BaseModel):
    """Response model for the /ask endpoint."""

    answer: str
    model: str
    input_tokens: int
    output_tokens: int
    request_id: str


class HealthResponse(BaseModel):
    """Response model for the /health endpoint."""

    status: str
    model: str
    version: str
    uptime_seconds: float


class ErrorResponse(BaseModel):
    """Response model for errors."""

    detail: str
    request_id: str
