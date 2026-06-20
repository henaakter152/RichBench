from richbench.stats import compute_final_metrics, _percentile


def _make_record(latency, success=True, status=200):
    return {"latency": latency, "success": success, "status": status}


def test_percentile_single_value_never_indexes_out_of_bounds():
    assert _percentile([42.0], 0.50) == 42.0
    assert _percentile([42.0], 0.95) == 42.0
    assert _percentile([42.0], 0.99) == 42.0


def test_percentile_empty_list_returns_zero():
    assert _percentile([], 0.50) == 0.0


def test_percentile_basic_ordering():
    data = sorted([float(i) for i in range(1, 101)])  # 1..100
    p50 = _percentile(data, 0.50)
    p95 = _percentile(data, 0.95)
    p99 = _percentile(data, 0.99)
    assert p50 <= p95 <= p99
    assert data[0] <= p50 <= data[-1]


def test_compute_final_metrics_single_successful_request():
    payload = [_make_record(123.4)]
    result = compute_final_metrics(payload, total_elapsed_time=0.5)

    assert result["total_count"] == 1
    assert result["success_count"] == 1
    assert result["failed_count"] == 0
    assert result["p50_latency"] == 123.4
    assert result["p95_latency"] == 123.4
    assert result["p99_latency"] == 123.4
    assert result["min_latency"] == 123.4
    assert result["max_latency"] == 123.4


def test_compute_final_metrics_all_failures_returns_zeroed_stats():
    payload = [
        _make_record(50.0, success=False, status=408),
        _make_record(60.0, success=False, status="NET_ERR"),
    ]
    result = compute_final_metrics(payload, total_elapsed_time=1.0)

    assert result["total_count"] == 2
    assert result["success_count"] == 0
    assert result["failed_count"] == 2
    assert result["p50_latency"] == 0.0
    assert result["raw_distribution"] == []


def test_compute_final_metrics_zero_duration_does_not_raise_division_error():
    payload = [_make_record(10.0)]
    # Simulate an essentially instantaneous run (e.g. mocked/cached response).
    result = compute_final_metrics(payload, total_elapsed_time=0.0)
    assert result["requests_per_sec"] > 0


def test_compute_final_metrics_mixed_results():
    payload = [
        _make_record(10.0),
        _make_record(20.0),
        _make_record(30.0),
        _make_record(99.0, success=False, status="NET_ERR"),
    ]
    result = compute_final_metrics(payload, total_elapsed_time=2.0)

    assert result["total_count"] == 4
    assert result["success_count"] == 3
    assert result["failed_count"] == 1
    assert result["min_latency"] == 10.0
    assert result["max_latency"] == 30.0
    assert result["requests_per_sec"] == 2.0
