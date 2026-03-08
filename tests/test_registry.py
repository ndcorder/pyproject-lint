"""Tests for registry module."""

from pyproject_lint.models import Diagnostic, Severity
from pyproject_lint.registry import (
    clear_rules,
    detect_backend,
    get_rules,
    register_rule,
    run_rules,
)


def setup_function():
    clear_rules()


def test_register_and_get_rules():
    @register_rule("test-rule")
    def my_rule(data):
        return []

    rules = get_rules()
    assert "test-rule" in rules
    assert rules["test-rule"] is my_rule


def test_run_rules_empty():
    result = run_rules({})
    assert len(result.diagnostics) == 0


def test_run_rules_with_diagnostics():
    @register_rule("always-warn")
    def warn_rule(data):
        return [
            Diagnostic(
                rule_id="always-warn",
                severity=Severity.WARNING,
                message="test warning",
            )
        ]

    result = run_rules({})
    assert len(result.diagnostics) == 1
    assert result.diagnostics[0].rule_id == "always-warn"


def test_detect_backend_setuptools():
    data = {"build-system": {"build-backend": "setuptools.build_meta"}}
    assert detect_backend(data) == "setuptools"


def test_detect_backend_poetry():
    data = {"build-system": {"build-backend": "poetry.core.masonry.api"}}
    assert detect_backend(data) == "poetry"


def test_detect_backend_hatch():
    data = {"build-system": {"build-backend": "hatchling.build"}}
    assert detect_backend(data) == "hatch"


def test_detect_backend_uv():
    data = {"tool": {"uv": {"dev-dependencies": []}}}
    assert detect_backend(data) == "uv"


def test_detect_backend_none():
    assert detect_backend({}) is None


def test_clear_rules():
    @register_rule("temp")
    def temp_rule(data):
        return []

    assert "temp" in get_rules()
    clear_rules()
    assert "temp" not in get_rules()
