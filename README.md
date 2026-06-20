# RichBench

An ultra-fast, local, terminal-based API benchmarking and performance analyzer tool.

RichBench fires concurrent asynchronous HTTP requests at a target URL, tracks
progress with a live `rich` dashboard, and reports latency percentiles
(p50/p95/p99), throughput, and a distribution breakdown when the run completes.

## Features

- **Bounded concurrency** via `asyncio.Semaphore` + `httpx` connection pooling (HTTP/2 enabled)
- **Live terminal dashboard** with spinner, progress bar, and per-request status
- **Latency statistics**: min, max, mean, p50, p95, p99
- **ASCII distribution chart** showing how latencies cluster across tiers
- **Clean error handling** — no raw tracebacks, safe Ctrl+C interruption

## Installation

**Requires Python 3.12+.**

```bash
python3 --version
```

A Python version below 3.12 will cause the install to fail — upgrade Python
before proceeding in that case.

### Option A — using `uv` (recommended, faster)

`uv` must be installed separately as a prerequisite
([install guide](https://docs.astral.sh/uv/getting-started/installation/)).
Use Option B below if `uv` is not available.

```bash
cd richbench
uv pip install -e .
```

### Option B — using plain `pip`

On some systems (recent Ubuntu/Debian, etc.) installing directly into the
system Python is blocked with an `externally-managed-environment` error.
A virtual environment avoids this:

```bash
cd richbench
python3 -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate
pip install -e .
```

To install into the system Python regardless:

```bash
pip install -e . --break-system-packages
```

### Installing with test dependencies

```bash
uv pip install -e ".[dev]"
# or, inside an activated venv:
pip install -e ".[dev]"
```

## Usage

```bash
richbench <URL> [OPTIONS]
```

### Options

| Flag | Short | Default | Description |
|---|---|---|---|
| `--requests` | `-r` | 100 | Total number of requests to send |
| `--concurrency` | `-c` | 10 | Number of simultaneous workers |
| `--timeout` | `-t` | 5 | Per-request timeout in seconds |

### Examples

```bash
# Basic benchmark with defaults
richbench https://api.github.com

# 500 requests, 50 concurrent workers, 10s timeout
richbench https://api.github.com --requests 500 --concurrency 50 --timeout 10

# Short flags
richbench https://api.github.com -r 200 -c 25 -t 5

# Run as a module
python -m richbench https://api.github.com
```

### Sample output

```
🚀 BENCHMARK SEQUENCE EXECUTED SUCCESSFULLY

╭─────────────────────────────────────────────╮
│          System Throughput Analysis          │
│ Total Task Load Requests        200 units    │
│ Successful Execution (HTTP 200) 198 successes│
│ Dropped / Failed Connections    2 faults     │
│ ...                                          │
╰─────────────────────────────────────────────╯

📊 Latency Profile Cluster Mapping:
  Optimal        (   0.0ms ->   45.2ms): ████████████ 48.0%
  Standard       (  45.2ms ->   89.1ms): ██████████ 40.0%
  Degraded       (  89.1ms ->  142.7ms): ██ 9.0%
  Spike/Outlier  ( 142.7ms ->  310.4ms): █ 3.0%
```

## Running tests

```bash
uv pip install -e ".[dev]"
pytest -v
```

## License

MIT — see [LICENSE](LICENSE).
