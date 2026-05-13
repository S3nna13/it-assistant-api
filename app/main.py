"""FastAPI application for the IT Assistant API."""

import logging
import time
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from .config import settings
from .llm import ask, ask_stream
from .middleware import RequestLoggingMiddleware
from .models import AskRequest, AskResponse, ErrorResponse, HealthResponse
from .rate_limiter import RateLimiter

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper()))
logger = logging.getLogger("it-assistant")

startup_time = time.time()
rate_limiter = RateLimiter(settings.RATE_LIMIT_PER_MINUTE)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME}")
    logger.info(f"Model: {settings.MODEL}")
    yield
    logger.info("Shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="FastAPI backend for IT helpdesk Q\u0026A powered by Anthropic Claude.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggingMiddleware)


def _check_api_key(request: Request):
    if settings.API_KEY:
        header_key = request.headers.get("X-API-Key")
        if header_key != settings.API_KEY:
            raise HTTPException(status_code=401, detail="Invalid or missing API key")


def _check_rate_limit(request: Request):
    client_ip = request.client.host if request.client else "unknown"
    allowed, remaining, reset_in = rate_limiter.is_allowed(client_ip)
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(reset_in), "X-RateLimit-Remaining": "0"},
        )
    return remaining


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
    logger.exception("Unhandled exception")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(detail=str(exc), request_id=request_id).model_dump(),
    )


@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="healthy",
        model=settings.MODEL,
        version="1.0.0",
        uptime_seconds=round(time.time() - startup_time, 2),
    )


@app.post("/ask", response_model=AskResponse)
async def ask_endpoint(request: Request, body: AskRequest):
    _check_api_key(request)
    remaining = _check_rate_limit(request)
    try:
        result = ask(body.question, body.context, body.category)
        response = AskResponse(**result)
        headers = {"X-RateLimit-Remaining": str(remaining)}
        return JSONResponse(content=response.model_dump(), headers=headers)
    except Exception as e:
        request_id = getattr(request.state, "request_id", str(uuid.uuid4()))
        raise HTTPException(status_code=502, detail=str(e)) from e


@app.post("/ask/stream")
async def ask_stream_endpoint(request: Request, body: AskRequest):
    _check_api_key(request)
    remaining = _check_rate_limit(request)

    async def event_generator():
        async for chunk in ask_stream(body.question, body.context, body.category):
            yield f"data: {chunk}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"X-RateLimit-Remaining": str(remaining)},
    )
