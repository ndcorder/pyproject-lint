"""Rule registry and runner for pyproject-lint."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pyproject_lint.models import Diagnostic, LintResult

RuleFunc = Callable[[dict[str, Any]], list[Diagnostic]]

_rules: dict[str, RuleFunc] = {}


def register_rule(rule_id: str) -> Callable[[RuleFunc], RuleFunc]:
    """Decorator to register a lint rule."""

    def decorator(func: RuleFunc) -> RuleFunc:
        _rules[rule_id] = func
        return func

    return decorator


def get_rules() -> dict[str, RuleFunc]:
    """Return all registered rules."""
    return dict(_rules)


def run_rules(
    data: dict[str, Any],
    backend: str | None = None,  # noqa: ARG001
) -> LintResult:
    """Run all registered rules against parsed TOML data.

    Each rule handles its own backend detection internally.
    """
    result = LintResult()
    for rule_func in _rules.values():
        diagnostics = rule_func(data)
        for d in diagnostics:
            result.add(d)
    return result


def detect_backend(data: dict[str, Any]) -> str | None:
    """Auto-detect the build backend from build-system config."""
    build_backend = data.get("build-system", {}).get("build-backend", "")
    if "setuptools" in build_backend:
        return "setuptools"
    if "poetry" in build_backend:
        return "poetry"
    if "hatchling" in build_backend or "hatch" in build_backend:
        return "hatch"
    if "flit" in build_backend:
        return "flit"
    # Check for uv-specific config
    if "tool" in data and "uv" in data["tool"]:
        return "uv"
    return None


def clear_rules() -> None:
    """Clear all registered rules. Used for testing."""
    _rules.clear()
