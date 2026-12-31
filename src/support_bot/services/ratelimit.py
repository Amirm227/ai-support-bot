"""In-memory sliding-window rate limiter (per user)."""

import time
from collections import defaultdict, deque
from collections.abc import Callable


class RateLimiter:
    def __init__(
        self,
        max_messages: int = 20,
        window_seconds: float = 60.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if max_messages < 1 or window_seconds <= 0:
            raise ValueError("rate limit values must be positive")
        self._max = max_messages
        self._window = window_seconds
        self._clock = clock
        self._hits: dict[int, deque[float]] = defaultdict(deque)

    def allow(self, user_id: int) -> bool:
        now = self._clock()
        hits = self._hits[user_id]
        while hits and hits[0] <= now - self._window:
            hits.popleft()
        if len(hits) >= self._max:
            return False
        hits.append(now)
        return True

    def retry_after(self, user_id: int) -> float:
        hits = self._hits.get(user_id)
        if not hits:
            return 0.0
        return max(0.0, self._window - (self._clock() - hits[0]))
