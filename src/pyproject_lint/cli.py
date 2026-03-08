"""CLI entry point for pyproject-lint."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

import pyproject_lint.rules.backend  # noqa: F401
import pyproject_lint.rules.classifiers  # noqa: F401
import pyproject_lint.rules.dependencies  # noqa: F401

# Import rules to trigger registration
import pyproject_lint.rules.pep  # noqa: F401
from pyproject_lint import __version__
from pyproject_lint.fixer import fix_file
from pyproject_lint.models import LintResult, Severity
from pyproject_lint.parser import ParseError, load_toml
from pyproject_lint.registry import detect_backend, run_rules

console = Console(stderr=True)

_SEVERITY_STYLES = {
    Severity.ERROR: "[bold red]error[/]",
    Severity.WARNING: "[yellow]warning[/]",
    Severity.INFO: "[blue]info[/]",
}


def _format_text(result: LintResult) -> None:
    """Print diagnostics as rich text."""
    if not result.diagnostics:
        console.print("[green]No issues found.[/]")
        return

    table = Table(show_header=True, header_style="bold")
    table.add_column("Severity", width=10)
    table.add_column("Rule", width=25)
    table.add_column("Location", width=30)
    table.add_column("Message")

    for d in sorted(result.diagnostics, key=lambda x: (x.severity.value, x.key_path)):
        sev_display = _SEVERITY_STYLES.get(d.severity, d.severity.value)
        fix_marker = " [dim](fixable)[/]" if d.fix else ""
        table.add_row(sev_display, d.rule_id, d.key_path, d.message + fix_marker)

    console.print(table)
    console.print()
    console.print(
        f"Found {result.error_count} error(s), "
        f"{result.warning_count} warning(s), "
        f"{result.fixable_count} fixable."
    )


def _format_json(result: LintResult) -> None:
    """Print diagnostics as JSON to stdout."""
    output = {
        "diagnostics": [d.to_dict() for d in result.diagnostics],
        "summary": {
            "errors": result.error_count,
            "warnings": result.warning_count,
            "fixable": result.fixable_count,
        },
    }
    click.echo(json.dumps(output, indent=2))


@click.group()
@click.version_option(version=__version__, prog_name="pyproject-lint")
def main() -> None:
    """A dedicated linter and auto-fixer for pyproject.toml files."""


@main.command()
@click.argument("path", default="pyproject.toml", type=click.Path(exists=False))
@click.option(
    "--backend",
    type=click.Choice(["setuptools", "poetry", "hatch", "uv", "auto"]),
    default="auto",
    help="Force a specific backend for validation.",
)
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json"]),
    default="text",
    help="Output format.",
)
def check(path: str, backend: str, output_format: str) -> None:
    """Validate a pyproject.toml file."""
    filepath = Path(path)

    try:
        data = load_toml(filepath)
    except ParseError as e:
        console.print(f"[bold red]Error:[/] {e}")
        sys.exit(1)

    detected = detect_backend(data) if backend == "auto" else backend
    result = run_rules(data, backend=detected)

    if output_format == "json":
        _format_json(result)
    else:
        _format_text(result)

    if result.has_errors:
        sys.exit(1)


@main.command()
@click.argument("path", default="pyproject.toml", type=click.Path(exists=False))
@click.option("--dry-run", is_flag=True, help="Show what would change without writing.")
@click.option(
    "--backend",
    type=click.Choice(["setuptools", "poetry", "hatch", "uv", "auto"]),
    default="auto",
    help="Force a specific backend for validation.",
)
def fix(path: str, dry_run: bool, backend: str) -> None:
    """Auto-fix common issues in a pyproject.toml file."""
    filepath = Path(path)

    try:
        data = load_toml(filepath)
    except ParseError as e:
        console.print(f"[bold red]Error:[/] {e}")
        sys.exit(1)

    detected = detect_backend(data) if backend == "auto" else backend
    result = run_rules(data, backend=detected)

    if result.fixable_count == 0:
        console.print("[green]No fixable issues found.[/]")
        return

    output, fix_count = fix_file(filepath, data, result, dry_run=dry_run)

    if dry_run:
        console.print(f"[yellow]Would fix {fix_count} issue(s). Preview:[/]")
        click.echo(output)
    else:
        console.print(f"[green]Fixed {fix_count} issue(s) in {filepath}.[/]")

    # Re-check after fixes to show remaining issues
    if not dry_run:
        from pyproject_lint.parser import load_toml as reload

        new_data = reload(filepath)
        new_result = run_rules(new_data, backend=detected)
        if new_result.has_errors:
            console.print("[yellow]Remaining issues after fix:[/]")
            _format_text(new_result)
            sys.exit(1)
