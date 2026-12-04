import time
import asyncio
from typing import Callable, TypeVar, Awaitable, Any

T = TypeVar('T')


def _validate_params(
    max_retries: int,
    backoff_factor: float,
    max_backoff: float,
    sleep_fn: Callable[[float], Any],
    on_retry: Callable[[int, BaseException, float], None] | None,
) -> None:
    if max_retries < 0:
        raise ValueError('max_retries must be non‑negative')
    if backoff_factor <= 0:
        raise ValueError('backoff_factor must be positive')
    if max_backoff <= 0:
        raise ValueError('max_backoff must be positive')
    if not callable(sleep_fn):
        raise ValueError('sleep_fn must be callable')
    if on_retry is not None and not callable(on_retry):
        raise ValueError('on_retry must be callable when provided')


def retry_with_backoff(
    fn: Callable[[], T],
    *,
    max_retries: int = 3,
    backoff_factor: float = 0.5,
    max_backoff: float = 60.0,
    sleep_fn: Callable[[float], None] = time.sleep,
    on_retry: Callable[[int, BaseException, float], None] | None = None,
) -> T:
    """Execute *fn* with exponential backoff.

    Parameters
    ----------
    fn: Callable returning a value.
    max_retries: Number of retries after the initial failure.
    backoff_factor: Base backoff in seconds.
    max_backoff: Upper bound for backoff.
    sleep_fn: Function used to sleep; injected for testing.
    on_retry: Optional callback called before each sleep with the retry count (1‑based),
        the exception that caused the retry, and the backoff duration.
    """
    _validate_params(max_retries, backoff_factor, max_backoff, sleep_fn, on_retry)
    for attempt in range(max_retries + 1):
        try:
            return fn()
        except BaseException as exc:  # noqa: BLE001
            if attempt == max_retries:
                raise
            backoff = min(backoff_factor * (2 ** attempt), max_backoff)
            if on_retry is not None:
                on_retry(attempt + 1, exc, backoff)
            sleep_fn(backoff)
    # Unreachable
    raise RuntimeError('unreachable')


async def async_retry_with_backoff(
    fn: Callable[[], Awaitable[T]],
    *,
    max_retries: int = 3,
    backoff_factor: float = 0.5,
    max_backoff: float = 60.0,
    sleep_fn: Callable[[float], Awaitable[None]] = asyncio.sleep,
    on_retry: Callable[[int, BaseException, float], None] | None = None,
) -> T:
    """Asynchronous version of :func:`retry_with_backoff`.

    The *fn* callable must return an awaitable.
    """
    _validate_params(max_retries, backoff_factor, max_backoff, sleep_fn, on_retry)
    for attempt in range(max_retries + 1):
        try:
            return await fn()
        except BaseException as exc:  # noqa: BLE001
            if attempt == max_retries:
                raise
            backoff = min(backoff_factor * (2 ** attempt), max_backoff)
            if on_retry is not None:
                on_retry(attempt + 1, exc, backoff)
            await sleep_fn(backoff)
    raise RuntimeError('unreachable')
