"""Request logging middleware."""

import json
import logging
import time
import uuid

from fastapi import Request, Response

logger = logging.getLogger("it-assistant")


class RequestLoggingMiddleware:
    """Logs all requests with structured JSON output."""

    async def __call__(self, request: Request, call_next):
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id
        start = time.time()

        response: Response = await call_next(request)
        duration = round((time.time() - start) * 1000, 2)

        log_entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "response_time_ms": duration,
            "client_ip": request.client.host if request.client else None,
            "request_id": request_id,
        }
        logger.info(json.dumps(log_entry))
        response.headers["X-Request-ID"] = request_id
        return response
