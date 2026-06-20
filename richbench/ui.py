from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.console import Console
from typing import Dict, Any

console = Console()


class LiveDashboardContext:
    def __init__(self, target_workload: int):
        self.progress_tracker = Progress(
            SpinnerColumn(spinner_name="dots8", style="bold cyan"),
            TextColumn("[bold bright_white]{task.description}"),
            BarColumn(bar_width=40, complete_style="green", finished_style="bold bright_green"),
            TextColumn("[bold green]{task.percentage:>3.0f}%")
        )
        self.active_task = self.progress_tracker.add_task("Routing Pipelines...", total=target_workload)
        self.canvas = Live(self.progress_tracker, refresh_per_second=12, transient=True)

    def __enter__(self):
        self.canvas.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Always stop the Live renderer and restore the terminal, even on
        # KeyboardInterrupt or any other exception bubbling through.
        self.canvas.stop()
        # Returning False/None lets the exception (e.g. KeyboardInterrupt)
        # continue propagating to the caller, which handles it cleanly.
        return False

    def refresh_state(self, current_completed: int, execution_node: dict):
        status_label = execution_node.get("status", "UNKNOWN")
        style_color = "green" if execution_node.get("success") else "red"
        self.progress_tracker.update(
            self.active_task,
            completed=current_completed,
            description=f"Load Vectors Active (Status: [{style_color}]{status_label}[/{style_color}])"
        )


def render_live_dashboard(target_workload: int) -> LiveDashboardContext:
    return LiveDashboardContext(target_workload)


def display_final_report(calculated_analytics: Dict[str, Any]):
    """
    Renders the final text performance table along with a structured ASCII distribution bar chart.
    """
    console.print("\n[bold bright_green]🚀 BENCHMARK SEQUENCE EXECUTED SUCCESSFULLY[/bold bright_green]\n")

    stats_table = Table(title="System Throughput Analysis", show_header=True, header_style="bold bright_magenta", box=None)
    stats_table.add_column("Telemetry Target", style="bright_white")
    stats_table.add_column("Calculated Output Metrics", justify="right", style="bold cyan")

    stats_table.add_row("Total Task Load Requests", f"{calculated_analytics['total_count']} units")
    stats_table.add_row("Successful Execution (HTTP 200)", f"[bright_green]{calculated_analytics['success_count']} successes[/bright_green]")
    stats_table.add_row("Dropped / Failed Connections", f"[bright_red]{calculated_analytics['failed_count']} faults[/bright_red]")
    stats_table.add_row("Total Deployment Duration", f"{calculated_analytics['duration_secs']:.4f} seconds")
    stats_table.add_row("System Requests Per Second (RPS)", f"[bold bright_yellow]{calculated_analytics['requests_per_sec']:.2f} req/s[/bold bright_yellow]")
    stats_table.add_row("Absolute Minimum Response Latency", f"{calculated_analytics['min_latency']:.2f} ms")
    stats_table.add_row("Calculated Arithmetic Mean Latency", f"{calculated_analytics['mean_latency']:.2f} ms")
    stats_table.add_row("Median Performance Level (p50)", f"{calculated_analytics['p50_latency']:.2f} ms")
    stats_table.add_row("High Load-Sustained Percentile (p95)", f"{calculated_analytics['p95_latency']:.2f} ms")
    stats_table.add_row("System Peak Outlier Percentile (p99)", f"[bold bright_red]{calculated_analytics['p99_latency']:.2f} ms[/bold bright_red]")

    console.print(Panel(stats_table, border_style="bright_blue", expand=False))

    console.print("\n[bold bright_white]📊 Latency Profile Cluster Mapping:[/bold bright_white]")
    raw_times = calculated_analytics.get("raw_distribution", [])
    if raw_times:
        interval_caps = [0, calculated_analytics["p50_latency"], calculated_analytics["p95_latency"], calculated_analytics["p99_latency"], calculated_analytics["max_latency"]]
        tier_tags = ["Optimal", "Standard", "Degraded", "Spike/Outlier"]
        colors = ["bright_green", "green", "yellow", "bright_red"]

        for idx in range(len(tier_tags)):
            lower_bound, upper_bound = interval_caps[idx], interval_caps[idx + 1]
            cluster_count = sum(1 for data_point in raw_times if lower_bound <= data_point <= upper_bound)
            ratio_percentage = (cluster_count / len(raw_times)) * 100
            visual_bar = "█" * int(ratio_percentage // 4)
            console.print(f"  [{colors[idx]}]{tier_tags[idx]:<14}[/{colors[idx]}] ({lower_bound:>6.1f}ms -> {upper_bound:>6.1f}ms): {visual_bar} {ratio_percentage:.1f}%")
    else:
        console.print("  [dim]No successful requests recorded — no latency distribution to display.[/dim]")
