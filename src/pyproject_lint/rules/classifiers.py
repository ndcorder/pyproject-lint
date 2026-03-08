"""Classifier validation rules."""

from __future__ import annotations

from difflib import get_close_matches
from typing import Any

from pyproject_lint.models import Diagnostic, Severity
from pyproject_lint.registry import register_rule

# Try to use trove-classifiers package, fall back to a basic check
try:
    from trove_classifiers import classifiers as _valid_classifiers

    KNOWN_CLASSIFIERS: set[str] = set(_valid_classifiers)
except ImportError:
    KNOWN_CLASSIFIERS = set()


def _make_classifier_fix(bad: str, good: str) -> Any:
    """Create a fix that replaces a bad classifier with a good one."""

    def fix(data: dict[str, Any]) -> dict[str, Any]:
        classifiers = data.get("project", {}).get("classifiers", [])
        data.setdefault("project", {})["classifiers"] = [
            good if c == bad else c for c in classifiers
        ]
        return data

    return fix


@register_rule("classifiers")
def check_classifiers(data: dict[str, Any]) -> list[Diagnostic]:
    """Validate project classifiers against the PyPI classifier database."""
    diagnostics: list[Diagnostic] = []
    project = data.get("project", {})
    classifiers = project.get("classifiers")

    if classifiers is None:
        return diagnostics

    if not isinstance(classifiers, list):
        diagnostics.append(
            Diagnostic(
                rule_id="classifiers",
                severity=Severity.ERROR,
                message="project.classifiers must be a list of strings.",
                key_path="project.classifiers",
            )
        )
        return diagnostics

    if not KNOWN_CLASSIFIERS:
        # Can't validate without the database
        return diagnostics

    seen: set[str] = set()
    for i, classifier in enumerate(classifiers):
        if not isinstance(classifier, str):
            diagnostics.append(
                Diagnostic(
                    rule_id="classifiers",
                    severity=Severity.ERROR,
                    message=f"project.classifiers[{i}] must be a string.",
                    key_path=f"project.classifiers[{i}]",
                )
            )
            continue

        # Check for duplicates
        if classifier in seen:
            diagnostics.append(
                Diagnostic(
                    rule_id="classifiers",
                    severity=Severity.WARNING,
                    message=f"Duplicate classifier: '{classifier}'.",
                    key_path=f"project.classifiers[{i}]",
                )
            )
            continue
        seen.add(classifier)

        # Check against known classifiers
        if classifier not in KNOWN_CLASSIFIERS:
            matches = get_close_matches(classifier, KNOWN_CLASSIFIERS, n=1, cutoff=0.8)
            if matches:
                diagnostics.append(
                    Diagnostic(
                        rule_id="classifiers",
                        severity=Severity.ERROR,
                        message=(
                            f"Unknown classifier '{classifier}'."
                            f" Did you mean '{matches[0]}'?"
                        ),
                        key_path=f"project.classifiers[{i}]",
                        fix=_make_classifier_fix(
                            classifier,
                            matches[0],
                        ),
                    )
                )
            else:
                diagnostics.append(
                    Diagnostic(
                        rule_id="classifiers",
                        severity=Severity.ERROR,
                        message=f"Unknown classifier '{classifier}'.",
                        key_path=f"project.classifiers[{i}]",
                    )
                )

    return diagnostics
