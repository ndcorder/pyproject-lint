"""Dependency audit rules."""

from __future__ import annotations

import re
from typing import Any

from pyproject_lint.models import Diagnostic, Severity
from pyproject_lint.registry import register_rule

# Pattern to extract package name and version specifiers from a dependency string
_DEP_PATTERN = re.compile(
    r"^([A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?)"  # package name
    r"\s*"
    r"(.*?)$"  # version specifiers and extras
)

_PINNED_PATTERN = re.compile(r"==\s*[\d]")


def _sort_deps_fix(data: dict[str, Any]) -> dict[str, Any]:
    """Sort dependencies alphabetically."""
    project = data.get("project", {})
    if "dependencies" in project:
        project["dependencies"] = sorted(
            project["dependencies"], key=lambda d: d.lower()
        )
    return data


@register_rule("deps-audit")
def check_dependencies(data: dict[str, Any]) -> list[Diagnostic]:
    """Audit project dependencies for common issues."""
    diagnostics: list[Diagnostic] = []
    project = data.get("project", {})
    deps = project.get("dependencies", [])

    if not isinstance(deps, list):
        return diagnostics

    seen_names: dict[str, int] = {}
    is_unsorted = False
    prev_name = ""

    for i, dep in enumerate(deps):
        if not isinstance(dep, str):
            continue

        match = _DEP_PATTERN.match(dep.strip())
        if not match:
            continue

        name = match.group(1).lower()
        rest = match.group(3).strip()

        # Check for pinned versions without flexibility
        if _PINNED_PATTERN.search(rest) and ">=" not in rest and "~=" not in rest:
            diagnostics.append(
                Diagnostic(
                    rule_id="deps-audit",
                    severity=Severity.WARNING,
                    message=(
                        f"Dependency '{dep}' uses exact pinning."
                        " Consider using >= or ~= for flexibility."
                    ),
                    key_path=f"project.dependencies[{i}]",
                )
            )

        # Check for duplicates
        if name in seen_names:
            diagnostics.append(
                Diagnostic(
                    rule_id="deps-audit",
                    severity=Severity.WARNING,
                    message=(
                        f"Duplicate dependency '{name}'"
                        f" (first at index {seen_names[name]})."
                    ),
                    key_path=f"project.dependencies[{i}]",
                )
            )
        seen_names[name] = i

        # Check sort order
        if name < prev_name:
            is_unsorted = True
        prev_name = name

    if is_unsorted and len(deps) > 1:
        diagnostics.append(
            Diagnostic(
                rule_id="deps-audit",
                severity=Severity.INFO,
                message="Dependencies are not sorted alphabetically.",
                key_path="project.dependencies",
                fix=_sort_deps_fix,
            )
        )

    # Check optional-dependencies for duplicates with main deps
    opt_deps = project.get("optional-dependencies", {})
    if isinstance(opt_deps, dict):
        for group_name, group_deps in opt_deps.items():
            if not isinstance(group_deps, list):
                continue
            group_seen: dict[str, int] = {}
            for j, dep in enumerate(group_deps):
                if not isinstance(dep, str):
                    continue
                match = _DEP_PATTERN.match(dep.strip())
                if not match:
                    continue
                dep_name = match.group(1).lower()

                # Duplicate within the same extras group
                if dep_name in group_seen:
                    diagnostics.append(
                        Diagnostic(
                            rule_id="deps-audit",
                            severity=Severity.WARNING,
                            message=(
                                f"Duplicate dependency '{dep_name}'"
                                f" in optional-dependencies.{group_name}."
                            ),
                            key_path=f"project.optional-dependencies.{group_name}[{j}]",
                        )
                    )
                group_seen[dep_name] = j

    return diagnostics
