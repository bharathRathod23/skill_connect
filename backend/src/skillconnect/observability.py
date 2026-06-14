"""
Logging configuration and request observability middleware.

- ``configure_logging()`` sets a consistent single-line format for the app
  and uvicorn loggers (level via SKILLCONNECT_LOG_LEVEL, default INFO).
- ``RequestLoggingMiddleware`` logs one line per request — method, path,
  status, duration, request id — and returns the id in ``X-Request-ID``
  so users can quote it in bug reports. Never logs request bodies or
  query strings (they can carry phone numbers and tokens).
"""
from __future__ import annotations

import logging
import os
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger("skillconnect.request")

_FORMAT = "%(asctime)s %(levelname)s %(name)s %(message)s"


def configure_logging() -> None:
    level = os.getenv("SKILLCONNECT_LOG_LEVEL", "INFO").upper()
    logging.basicConfig(level=level, format=_FORMAT)
    # Align uvicorn's loggers with ours; drop its access log (the middleware
    # below replaces it with a richer line).
    logging.getLogger("uvicorn.access").disabled = True
    for name in ("uvicorn", "uvicorn.error"):
        logging.getLogger(name).setLevel(level)


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = uuid.uuid4().hex[:12]
        start = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            duration_ms = (time.perf_counter() - start) * 1000
            logger.exception(
                "method=%s path=%s status=500 duration_ms=%.1f request_id=%s",
                request.method, request.url.path, duration_ms, request_id,
            )
            raise
        duration_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "method=%s path=%s status=%s duration_ms=%.1f request_id=%s client=%s diag=%s",
            request.method, request.url.path, response.status_code, duration_ms, request_id,
            request.headers.get("X-Client-Version", "-"),
            request.headers.get("X-Client-Diag", "-"),
        )
        response.headers["X-Request-ID"] = request_id
        return response
