"""Tests for fixer module."""

from pyproject_lint.fixer import apply_fixes
from pyproject_lint.models import Diagnostic, Severity


def test_apply_fixes_no_fixes():
    data = {"project": {"name": "foo"}}
    diags = [
        Diagnostic(rule_id="r1", severity=Severity.ERROR, message="no fix")
    ]
    result, count = apply_fixes(data, diags)
    assert count == 0
    assert result == data


def test_apply_fixes_with_fix():
    data = {"project": {"name": "foo", "dependencies": ["z", "a"]}}

    def sort_fix(d):
        d["project"]["dependencies"] = sorted(d["project"]["dependencies"])
        return d

    diags = [
        Diagnostic(
            rule_id="r1",
            severity=Severity.INFO,
            message="unsorted",
            fix=sort_fix,
        )
    ]
    result, count = apply_fixes(data, diags)
    assert count == 1
    assert result["project"]["dependencies"] == ["a", "z"]
    # Original unchanged
    assert data["project"]["dependencies"] == ["z", "a"]
