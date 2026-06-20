import asyncio
import time
import httpx
from typing import Dict, Any, List
from richbench.stats import compute_final_metrics
from richbench.ui import render_live_dashboard, display_final_report


async def fire_request(client: httpx.AsyncClient, url: str, semaphore: asyncio.Semaphore, timeout_secs: int) -> Dict[str, Any]:
    """
    Executes an isolated, non-blocking asynchronous HTTP GET performance probe.
    """
    async with semaphore:
        start_marker = time.perf_counter()
        try:
            response = await client.get(url, timeout=timeout_secs, follow_redirects=True)
            latency_ms = (time.perf_counter() - start_marker) * 1000
            return {
                "status": response.status_code,
                "latency": latency_ms,
                "success": response.status_code < 400
            }
        except httpx.TimeoutException:
            latency_ms = (time.perf_counter() - start_marker) * 1000
            return {"status": 408, "latency": latency_ms, "success": False}
        except httpx.HTTPStatusError as http_err:
            latency_ms = (time.perf_counter() - start_marker) * 1000
            return {"status": http_err.response.status_code, "latency": latency_ms, "success": False}
        except Exception:
            latency_ms = (time.perf_counter() - start_marker) * 1000
            return {"status": "NET_ERR", "latency": latency_ms, "success": False}


async def processing_pipeline(url: str, total_requests: int, concurrency: int, timeout_secs: int):
    """
    Coordinates asynchronous connection pooling mechanisms and orchestrates dynamic UI feedback updates.
    """
    semaphore = asyncio.Semaphore(concurrency)
    connection_limits = httpx.Limits(max_keepalive_connections=concurrency, max_connections=concurrency)

    execution_payloads: List[Dict[str, Any]] = []
    global_start_time = time.perf_counter()

    with render_live_dashboard(total_requests) as ui_controller:
        async with httpx.AsyncClient(limits=connection_limits, http2=True) as network_client:
            execution_tasks = [
                asyncio.create_task(fire_request(network_client, url, semaphore, timeout_secs))
                for _ in range(total_requests)
            ]

            for finished_task in asyncio.as_completed(execution_tasks):
                request_metrics = await finished_task
                execution_payloads.append(request_metrics)
                ui_controller.refresh_state(len(execution_payloads), request_metrics)

    global_end_time = time.perf_counter()
    run_duration_seconds = global_end_time - global_start_time

    calculated_analytics = compute_final_metrics(execution_payloads, run_duration_seconds)
    display_final_report(calculated_analytics)


def run_benchmark(url: str, total_requests: int, concurrency: int, timeout_secs: int):
    """
    Binds the low-level asynchronous runtime loop safely onto the calling operating system context thread.
    """
    asyncio.run(processing_pipeline(url, total_requests, concurrency, timeout_secs))
