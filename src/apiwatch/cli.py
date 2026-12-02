from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

import typer
from rich.console import Console
from rich.table import Table

from apiwatch import __version__
from apiwatch.checker import check_endpoint
from apiwatch.storage import (
    add_endpoint, connect, export_checks, get_endpoint, get_endpoints,
    get_history, remove_endpoint, save_check,
)

app = typer.Typer(name="apiwatch", help="A lightweight, local-first API uptime monitor.")
console = Console()


def validate_url(value: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise typer.BadParameter("URL must start with http:// or https://")
    return value


@app.command()
def version() -> None:
    """Show the installed version."""
    console.print(f"APIWatch {__version__}")


@app.command()
def add(
    url: str = typer.Argument(..., callback=validate_url),
    name: str = typer.Option(..., "--name", "-n"),
    expected_status: int = typer.Option(200, min=100, max=599),
    timeout: float = typer.Option(10.0, min=0.1, max=120),
) -> None:
    """Add an endpoint to the local monitor."""
    try:
        with connect() as db:
            add_endpoint(db, name.strip(), url, expected_status, timeout)
        console.print(f"[green]Added[/green] {name}: {url}")
    except Exception as exc:
        console.print(f"[red]Could not add endpoint: {exc}[/red]")
        raise typer.Exit(1) from exc


@app.command("list")
def list_endpoints() -> None:
    """List configured endpoints."""
    with connect() as db:
        endpoints = get_endpoints(db)
    if not endpoints:
        console.print("No endpoints yet. Use: apiwatch add URL --name NAME")
        return
    table = Table("Name", "URL", "Expected")
    for item in endpoints:
        table.add_row(item["name"], item["url"], str(item["expected_status"]))
    console.print(table)


@app.command()
def remove(name: str) -> None:
    """Remove an endpoint and its history."""
    with connect() as db:
        removed = remove_endpoint(db, name)
    if not removed:
        console.print(f"[yellow]No endpoint named {name!r}[/yellow]")
        raise typer.Exit(1)
    console.print(f"[green]Removed[/green] {name}")


@app.command()
def check(name: str | None = typer.Argument(None)) -> None:
    """Check all endpoints once, or check one named endpoint."""
    with connect() as db:
        endpoints = get_endpoints(db)
        if name:
            endpoint = get_endpoint(db, name)
            if endpoint is None:
                console.print(f"[red]Unknown endpoint: {name}[/red]")
                raise typer.Exit(1)
            endpoints = [endpoint]
        if not endpoints:
            console.print("No endpoints configured.")
            raise typer.Exit(1)
        table = Table("Endpoint", "Result", "HTTP", "Latency", "Details")
        failed = 0
        for endpoint in endpoints:
            result = check_endpoint(endpoint)
            save_check(db, endpoint["id"], result["success"], result["status_code"],
                       result["response_ms"], result["error"])
            failed += int(not result["success"])
            state = "[green]UP[/green]" if result["success"] else "[red]DOWN[/red]"
            code = str(result["status_code"]) if result["status_code"] else "—"
            latency = f'{result["response_ms"]} ms' if result["response_ms"] is not None else "—"
            table.add_row(endpoint["name"], state, code, latency, result["error"] or "OK")
        console.print(table)
        if failed:
            raise typer.Exit(1)


@app.command()
def history(
    name: str,
    limit: int = typer.Option(20, "--limit", "-l", min=1, max=500),
) -> None:
    """Show recent checks for an endpoint."""
    with connect() as db:
        if get_endpoint(db, name) is None:
            console.print(f"[red]Unknown endpoint: {name}[/red]")
            raise typer.Exit(1)
        rows = get_history(db, name, limit)
    table = Table("Checked at", "Result", "HTTP", "Latency", "Error")
    for row in rows:
        table.add_row(
            row["checked_at"], "[green]UP[/green]" if row["success"] else "[red]DOWN[/red]",
            str(row["status_code"] or "—"),
            f'{row["response_ms"]} ms' if row["response_ms"] is not None else "—",
            row["error"] or "—",
        )
    console.print(table)


@app.command()
def export(file: Path = typer.Argument(...)) -> None:
    """Export all recorded checks to JSON."""
    with connect() as db:
        payload = export_checks(db)
    file.write_text(payload + "\n", encoding="utf-8")
    json.loads(file.read_text(encoding="utf-8"))
    console.print(f"[green]Exported[/green] {file}")
