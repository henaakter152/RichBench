import asyncio
import httpx
import pytest
from unittest.mock import AsyncMock, MagicMock

from richbench.engine import fire_request


def _build_mock_client(status_code=200, raise_exc=None):
    client = AsyncMock(spec=httpx.AsyncClient)
    if raise_exc is not None:
        client.get.side_effect = raise_exc
    else:
        mock_response = MagicMock()
        mock_response.status_code = status_code
        client.get.return_value = mock_response
    return client


async def test_fire_request_success():
    client = _build_mock_client(status_code=200)
    semaphore = asyncio.Semaphore(1)

    result = await fire_request(client, "https://example.com", semaphore, timeout_secs=5)

    assert result["status"] == 200
    assert result["success"] is True
    assert result["latency"] >= 0


async def test_fire_request_http_error_status():
    client = _build_mock_client(status_code=500)
    semaphore = asyncio.Semaphore(1)

    result = await fire_request(client, "https://example.com", semaphore, timeout_secs=5)

    assert result["status"] == 500
    assert result["success"] is False


async def test_fire_request_timeout():
    client = _build_mock_client(raise_exc=httpx.TimeoutException("timed out"))
    semaphore = asyncio.Semaphore(1)

    result = await fire_request(client, "https://example.com", semaphore, timeout_secs=1)

    assert result["status"] == 408
    assert result["success"] is False


async def test_fire_request_generic_network_error():
    client = _build_mock_client(raise_exc=httpx.ConnectError("connection refused"))
    semaphore = asyncio.Semaphore(1)

    result = await fire_request(client, "https://example.com", semaphore, timeout_secs=1)

    assert result["status"] == "NET_ERR"
    assert result["success"] is False


async def test_fire_request_respects_semaphore_bound():
    """
    Verifies that no more than `concurrency` requests run concurrently by
    tracking the high-water mark of in-flight calls.
    """
    concurrency_limit = 2
    semaphore = asyncio.Semaphore(concurrency_limit)
    in_flight = 0
    max_in_flight = 0
    lock = asyncio.Lock()

    async def fake_get(*args, **kwargs):
        nonlocal in_flight, max_in_flight
        async with lock:
            in_flight += 1
            max_in_flight = max(max_in_flight, in_flight)
        await asyncio.sleep(0.05)
        async with lock:
            in_flight -= 1
        mock_response = MagicMock()
        mock_response.status_code = 200
        return mock_response

    client = AsyncMock(spec=httpx.AsyncClient)
    client.get.side_effect = fake_get

    tasks = [
        fire_request(client, "https://example.com", semaphore, timeout_secs=5)
        for _ in range(6)
    ]
    await asyncio.gather(*tasks)

    assert max_in_flight <= concurrency_limit
