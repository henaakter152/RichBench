import typer
import sys
from richbench.engine import run_benchmark

app = typer.Typer(
    name="richbench",
    help="RichBench: High-Performance Local Asynchronous API Load Testing Suite.",
    add_completion=False
)


@app.command()
def bench(
    url: str = typer.Argument(..., help="Target HTTP/HTTPS URL for performance evaluation"),
    requests: int = typer.Option(100, "--requests", "-r", help="Total number of iterations to execute"),
    concurrency: int = typer.Option(10, "--concurrency", "-c", help="Simultaneous connection worker limits"),
    timeout: int = typer.Option(5, "--timeout", "-t", help="Individual network request drop thresholds in seconds")
):
    """
    Executes a multi-threaded concurrent local load testing sequence against an API target endpoint.
    """
    if not url.startswith(("http://", "https://")):
        typer.secho("\n[x] Operational Failure: Target URL protocol must be explicit HTTP or HTTPS.", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

    if requests <= 0:
        typer.secho("\n[x] Operational Failure: --requests must be a positive integer.", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

    if concurrency <= 0:
        typer.secho("\n[x] Operational Failure: --concurrency must be a positive integer.", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

    if timeout <= 0:
        typer.secho("\n[x] Operational Failure: --timeout must be a positive integer.", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

    if concurrency > requests:
        typer.secho(f"\n[-] Configuration Warning: Concurrency ({concurrency}) exceeds total requested workload ({requests}). Scaling down concurrency workers to match total load size.", fg=typer.colors.YELLOW)
        concurrency = requests

    try:
        run_benchmark(url=url, total_requests=requests, concurrency=concurrency, timeout_secs=timeout)
    except KeyboardInterrupt:
        typer.secho("\n\n[!] Execution Interrupted: Benchmark session manually terminated via user signal. Exiting safely.", fg=typer.colors.YELLOW, bold=True)
        sys.exit(0)
    except Exception as fatal_error:
        typer.secho(f"\n[x] Fatal System Failure: {str(fatal_error)}", fg=typer.colors.RED, bold=True)
        sys.exit(1)
