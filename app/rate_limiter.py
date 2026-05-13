"""Simple in-memory rate limiter."""

import time
from collections import defaultdict


class RateLimiter:
    """Sliding window rate limiter per client IP."""

    def __init__(self, limit_per_minute: int):
        self.limit = limit_per_minute
        self.windows: dict[str, list[float]] = defaultdict(list)

    def is_allowed(self, key: str) -> tuple[bool, int, int]:
        """Check if request is allowed. Returns (allowed, remaining, reset_in)."""
        now = time.time()
        window = self.windows[key]
        # Remove expired entries (older than 60s)
        self.windows[key] = [t for t in window if now - t < 60]
        current = len(self.windows[key])
        if current >= self.limit:
            reset_in = int(60 - (now - self.windows[key][0]))
            return False, 0, max(reset_in, 1)
        self.windows[key].append(now)
        remaining = self.limit - current - 1
        return True, remaining, 0
