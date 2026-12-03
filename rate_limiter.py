import time
from collections import deque
from typing import Callable, Deque, Dict, Optional


class SlidingWindowRateLimiter:
    """A per-key sliding window rate limiter.

    Attributes:
        max_requests: Maximum allowed requests within the window.
        window_seconds: Length of the sliding window in seconds.
        time_fn: Callable returning the current time (monotonic by default).
    """

    def __init__(self, max_requests: int, window_seconds: float, time_fn: Callable[[], float] = time.monotonic) -> None:
        if max_requests <= 0:
            raise ValueError("max_requests must be > 0")
        if window_seconds <= 0:
            raise ValueError("window_seconds must be > 0")
        self.max_requests: int = max_requests
        self.window_seconds: float = window_seconds
        self.time_fn: Callable[[], float] = time_fn
        self._records: Dict[str, Deque[float]] = {}

    def _evict(self, key: str, now: float) -> None:
        """Remove timestamps older than the sliding window for *key*."""
        dq = self._records.get(key)
        if not dq:
            return
        cutoff = now - self.window_seconds
        while dq and dq[0] <= cutoff:
            dq.popleft()
        if not dq:
            # Clean up empty deques to keep dict tidy
            del self._records[key]

    def allow(self, key: str) -> bool:
        """Record a request for *key* if the quota permits.

        Returns ``True`` if the request is allowed (and recorded), ``False`` otherwise.
        """
        now = self.time_fn()
        self._evict(key, now)
        dq = self._records.setdefault(key, deque())
        if len(dq) < self.max_requests:
            dq.append(now)
            return True
        return False

    def remaining(self, key: str) -> int:
        """Return the number of remaining allowed requests for *key* in the current window."""
        now = self.time_fn()
        self._evict(key, now)
        dq = self._records.get(key, deque())
        return self.max_requests - len(dq)

    def reset(self, key: Optional[str] = None) -> None:
        """Reset the limiter state.

        If *key* is provided, only that key's quota is cleared; otherwise all keys are cleared.
        """
        if key is None:
            self._records.clear()
        else:
            self._records.pop(key, None)
