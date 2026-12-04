import pytest
import asyncio
from typing import List
from retry_utils import retry_with_backoff, async_retry_with_backoff


def test_retry_with_backoff_success_no_retry():
    calls: List[int] = []
    def fn():
        calls.append(1)
        return 42
    result = retry_with_backoff(fn, max_retries=2, backoff_factor=0.1, sleep_fn=lambda _: None)
    assert result == 42
    assert len(calls) == 1


def test_retry_with_backoff_retries_and_callback():
    attempts = []
    sleeps = []
    def sleep_fn(seconds):
        sleeps.append(seconds)
    def on_retry(count, exc, backoff):
        attempts.append((count, exc, backoff))
    counter = {'i': 0}
    def fn():
        counter['i'] += 1
        if counter['i'] < 3:
            raise ValueError('fail')
        return 'ok'
    result = retry_with_backoff(
        fn,
        max_retries=5,
        backoff_factor=0.2,
        sleep_fn=sleep_fn,
        on_retry=on_retry,
    )
    assert result == 'ok'
    # Two retries should have occurred
    assert len(attempts) == 2
    assert attempts[0][0] == 1  # first retry count
    assert isinstance(attempts[0][1], ValueError)
    assert attempts[0][2] == 0.2  # backoff for attempt 0
    assert attempts[1][0] == 2
    assert attempts[1][2] == 0.4  # backoff doubled
    assert sleeps == [0.2, 0.4]


def test_retry_with_backoff_invalid_params():
    with pytest.raises(ValueError):
        retry_with_backoff(lambda: 1, max_retries=-1)
    with pytest.raises(ValueError):
        retry_with_backoff(lambda: 1, backoff_factor=0)
    with pytest.raises(ValueError):
        retry_with_backoff(lambda: 1, max_backoff=0)
    with pytest.raises(ValueError):
        retry_with_backoff(lambda: 1, sleep_fn='not_callable')
    with pytest.raises(ValueError):
        retry_with_backoff(lambda: 1, on_retry='not_callable')


def test_async_retry_with_backoff_success():
    async def fn():
        return 7
    result = asyncio.run(async_retry_with_backoff(fn, sleep_fn=lambda _: asyncio.sleep(0)))
    assert result == 7


def test_async_retry_with_backoff_retries_and_callback():
    attempts = []
    sleeps = []
    async def sleep_fn(seconds):
        sleeps.append(seconds)
        await asyncio.sleep(0)
    def on_retry(count, exc, backoff):
        attempts.append((count, exc, backoff))
    counter = {'i': 0}
    async def fn():
        counter['i'] += 1
        if counter['i'] < 2:
            raise RuntimeError('boom')
        return 'done'
    result = asyncio.run(
        async_retry_with_backoff(
            fn,
            max_retries=3,
            backoff_factor=0.3,
            sleep_fn=sleep_fn,
            on_retry=on_retry,
        )
    )
    assert result == 'done'
    assert len(attempts) == 1
    assert attempts[0][0] == 1
    assert isinstance(attempts[0][1], RuntimeError)
    assert attempts[0][2] == 0.3
    assert sleeps == [0.3]
