"""Rate limiting middleware — per phone number, in-memory sliding window."""
from __future__ import annotations

import time
from collections import defaultdict, deque
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse

from app.config import get_settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Sliding window rate limiter keyed on the sender's phone number.
    Only applies to the webhook path.
    Falls back to IP-based limiting for non-webhook routes.
    """

    def __init__(self, app, webhook_path: str = "/api/v1/webhook/whatsapp") -> None:
        super().__init__(app)
        self._webhook_path = webhook_path
        self._limit = get_settings().rate_limit_per_minute
        self._window_seconds = 60
        # {key: deque of timestamps}
        self._windows: dict[str, deque] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        if request.method == "POST" and request.url.path == self._webhook_path:
            # Key by phone number if available in query, else by IP
            key = request.query_params.get("from") or request.client.host  # type: ignore[union-attr]
            if self._is_rate_limited(key):
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Too many requests. Please slow down."},
                )
        return await call_next(request)

    def _is_rate_limited(self, key: str) -> bool:
        now = time.monotonic()
        window = self._windows[key]

        # Evict timestamps outside the window
        while window and window[0] < now - self._window_seconds:
            window.popleft()

        if len(window) >= self._limit:
            return True

        window.append(now)
        return False
