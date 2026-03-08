"""Tests for models module."""

from pyproject_lint.models import Diagnostic, LintResult, Severity


def test_severity_values():
    assert Severity.ERROR.value == "error"
    assert Severity.WARNING.value == "warning"
    assert Severity.INFO.value == "info"


def test_diagnostic_to_dict():
    d = Diagnostic(
        rule_id="test-rule",
        severity=Severity.ERROR,
        message="test message",
        key_path="project.name",
    )
    result = d.to_dict()
    assert result == {
        "rule_id": "test-rule",
        "severity": "error",
        "message": "test message",
        "key_path": "project.name",
    }


def test_diagnostic_with_fix():
    def my_fix(data):
        return data

    d = Diagnostic(
        rule_id="test-rule",
        severity=Severity.WARNING,
        message="fixable",
        fix=my_fix,
    )
    assert d.fix is not None


def test_lint_result_empty():
    result = LintResult()
    assert not result.has_errors
    assert result.error_count == 0
    assert result.warning_count == 0
    assert result.fixable_count == 0


def test_lint_result_counts():
    result = LintResult()
    result.add(
        Diagnostic(rule_id="r1", severity=Severity.ERROR, message="e1")
    )
    result.add(
        Diagnostic(rule_id="r2", severity=Severity.WARNING, message="w1")
    )
    result.add(
        Diagnostic(
            rule_id="r3",
            severity=Severity.INFO,
            message="i1",
            fix=lambda d: d,
        )
    )
    assert result.has_errors
    assert result.error_count == 1
    assert result.warning_count == 1
    assert result.fixable_count == 1


def test_lint_result_merge():
    r1 = LintResult()
    r1.add(Diagnostic(rule_id="a", severity=Severity.ERROR, message="a"))
    r2 = LintResult()
    r2.add(Diagnostic(rule_id="b", severity=Severity.WARNING, message="b"))
    r1.merge(r2)
    assert len(r1.diagnostics) == 2
