import statistics
from typing import List, Dict, Any


def _percentile(sorted_values: List[float], pct: float) -> float:
    """
    Nearest-rank percentile lookup that is always safely bounded between
    index 0 and len(sorted_values) - 1, regardless of sample size.
    Works correctly even when sorted_values has exactly one element.
    """
    n = len(sorted_values)
    if n == 0:
        return 0.0
    if n == 1:
        return sorted_values[0]

    # ceil-based nearest-rank method, clamped into valid range
    rank = max(1, min(n, int(-(-pct * n // 1))))  # ceil(pct * n) without importing math
    index = rank - 1
    index = max(0, min(index, n - 1))
    return sorted_values[index]


def compute_final_metrics(payload_data: List[Dict[str, Any]], total_elapsed_time: float) -> Dict[str, Any]:
    """
    Transforms raw operational response metrics into precise statistical evaluation matrices.
    """
    valid_latencies = sorted([record["latency"] for record in payload_data if record["success"]])
    total_count = len(payload_data)

    successful_probes = sum(1 for record in payload_data if record["success"] and record["status"] == 200)
    failed_probes = total_count - successful_probes

    safe_duration = total_elapsed_time if total_elapsed_time > 0 else 1e-9
    requests_per_sec = total_count / safe_duration

    if not valid_latencies:
        return {
            "total_count": total_count, "success_count": 0, "failed_count": total_count,
            "duration_secs": total_elapsed_time, "requests_per_sec": 0.0,
            "min_latency": 0.0, "max_latency": 0.0, "mean_latency": 0.0, "p50_latency": 0.0,
            "p95_latency": 0.0, "p99_latency": 0.0, "raw_distribution": []
        }

    return {
        "total_count": total_count,
        "success_count": successful_probes,
        "failed_count": failed_probes,
        "duration_secs": total_elapsed_time,
        "requests_per_sec": requests_per_sec,
        "min_latency": valid_latencies[0],
        "max_latency": valid_latencies[-1],
        "mean_latency": statistics.mean(valid_latencies),
        "p50_latency": _percentile(valid_latencies, 0.50),
        "p95_latency": _percentile(valid_latencies, 0.95),
        "p99_latency": _percentile(valid_latencies, 0.99),
        "raw_distribution": valid_latencies
    }
