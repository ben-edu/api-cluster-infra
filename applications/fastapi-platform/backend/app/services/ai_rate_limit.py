import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request


class InMemoryRateLimiter:
    def __init__(self, limit: int, window_seconds: int) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self.hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = time.time()
        bucket = self.hits[key]

        while bucket and now - bucket[0] > self.window_seconds:
            bucket.popleft()

        if len(bucket) >= self.limit:
            raise HTTPException(
                status_code=429,
                detail=(
                    f"Rate limit exceeded: max {self.limit} requests "
                    f"per {self.window_seconds} seconds"
                ),
            )

        bucket.append(now)


ai_rate_limiter = InMemoryRateLimiter(limit=20, window_seconds=60)


def get_rate_limit_key(request: Request) -> str:
    client_host = request.client.host if request.client else "unknown"
    auth_header = request.headers.get("authorization", "")
    return f"{client_host}|{auth_header}"


def enforce_ai_rate_limit(request: Request) -> None:
    key = get_rate_limit_key(request)
    ai_rate_limiter.check(key)
