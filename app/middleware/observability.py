"""
Observability Middleware
========================

FastAPI middleware that instruments every HTTP request with:
- Request count (by method, normalized path, status code)
- Request latency histogram (by method, normalized path)

Path normalization collapses UUIDs and numeric IDs so Prometheus
doesn't create an unbounded number of label combinations:
  /hitl/approvals/054fda1d-... → /hitl/approvals/{id}
  /forecasts/42               → /forecasts/{id}
"""

import re
import time
import logging

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from services.observability import http_requests_total, http_request_duration

logger = logging.getLogger(__name__)

# Patterns to normalize dynamic path segments
_UUID_RE = re.compile(
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I
)
_NUMERIC_RE = re.compile(r"/\d+")


def _normalize_path(path: str) -> str:
    """Replace UUIDs and bare numeric IDs with placeholder tokens."""
    path = _UUID_RE.sub("{id}", path)
    path = _NUMERIC_RE.sub("/{id}", path)
    return path


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """
    Records Prometheus HTTP metrics for every request.

    Skips /metrics itself to avoid self-referential noise.
    """

    async def dispatch(self, request: Request, call_next):
        # Skip the /metrics scrape endpoint itself
        if request.url.path == "/metrics":
            return await call_next(request)

        start = time.perf_counter()
        path = _normalize_path(request.url.path)

        try:
            response = await call_next(request)
            status = str(response.status_code)
        except Exception as exc:
            status = "500"
            http_requests_total.labels(
                method=request.method, path=path, status=status
            ).inc()
            http_request_duration.labels(
                method=request.method, path=path
            ).observe(time.perf_counter() - start)
            raise

        http_requests_total.labels(
            method=request.method, path=path, status=status
        ).inc()
        http_request_duration.labels(
            method=request.method, path=path
        ).observe(time.perf_counter() - start)

        return response
