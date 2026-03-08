"""PEP 517/518/621/735 validation rules."""

from __future__ import annotations

import re
from typing import Any

from pyproject_lint.models import Diagnostic, Severity
from pyproject_lint.registry import register_rule

# Valid PEP 621 project keys
_PEP621_KEYS = {
    "name",
    "version",
    "description",
    "readme",
    "requires-python",
    "license",
    "license-files",
    "authors",
    "maintainers",
    "keywords",
    "classifiers",
    "urls",
    "scripts",
    "gui-scripts",
    "entry-points",
    "dependencies",
    "optional-dependencies",
    "dynamic",
}


@register_rule("pep517-build-system")
def check_pep517_build_system(data: dict[str, Any]) -> list[Diagnostic]:
    """PEP 517/518: Validate [build-system] table."""
    diagnostics: list[Diagnostic] = []
    build_system = data.get("build-system")

    if build_system is None:
        # Not strictly required, but recommended
        diagnostics.append(
            Diagnostic(
                rule_id="pep517-build-system",
                severity=Severity.WARNING,
                message=(
                    "Missing [build-system] table. Consider adding one per PEP 517/518."
                ),
                key_path="build-system",
            )
        )
        return diagnostics

    if not isinstance(build_system, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="pep517-build-system",
                severity=Severity.ERROR,
                message="[build-system] must be a table.",
                key_path="build-system",
            )
        )
        return diagnostics

    # PEP 518: requires is mandatory
    if "requires" not in build_system:
        diagnostics.append(
            Diagnostic(
                rule_id="pep517-build-system",
                severity=Severity.ERROR,
                message="[build-system] must have a 'requires' key (PEP 518).",
                key_path="build-system.requires",
            )
        )
    elif not isinstance(build_system["requires"], list):
        diagnostics.append(
            Diagnostic(
                rule_id="pep517-build-system",
                severity=Severity.ERROR,
                message="build-system.requires must be a list of strings.",
                key_path="build-system.requires",
            )
        )

    # PEP 517: build-backend is required if requires is present
    if "requires" in build_system and "build-backend" not in build_system:
        diagnostics.append(
            Diagnostic(
                rule_id="pep517-build-system",
                severity=Severity.WARNING,
                message=(
                    "[build-system] has 'requires' but no"
                    " 'build-backend'. Consider adding"
                    " one (PEP 517)."
                ),
                key_path="build-system.build-backend",
            )
        )

    if "build-backend" in build_system and not isinstance(
        build_system["build-backend"], str
    ):
        diagnostics.append(
            Diagnostic(
                rule_id="pep517-build-system",
                severity=Severity.ERROR,
                message="build-system.build-backend must be a string.",
                key_path="build-system.build-backend",
            )
        )

    return diagnostics


@register_rule("pep621-metadata")
def check_pep621_metadata(data: dict[str, Any]) -> list[Diagnostic]:
    """PEP 621: Validate [project] table metadata."""
    diagnostics: list[Diagnostic] = []
    project = data.get("project")

    if project is None:
        # No project table — might be a build-only config
        return diagnostics

    if not isinstance(project, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="pep621-metadata",
                severity=Severity.ERROR,
                message="[project] must be a table.",
                key_path="project",
            )
        )
        return diagnostics

    dynamic = project.get("dynamic", [])

    # Check required fields
    if "name" not in project:
        diagnostics.append(
            Diagnostic(
                rule_id="pep621-metadata",
                severity=Severity.ERROR,
                message=(
                    "[project] must have a 'name' field"
                    " (PEP 621). 'name' cannot be dynamic."
                ),
                key_path="project.name",
            )
        )

    if "name" in project:
        name = project["name"]
        if not isinstance(name, str):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="project.name must be a string.",
                    key_path="project.name",
                )
            )
        elif not re.match(r"^([A-Za-z0-9]([A-Za-z0-9._-]*[A-Za-z0-9])?)$", name):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.WARNING,
                    message=(
                        f"project.name '{name}' may not be"
                        " a valid package name (PEP 508)."
                    ),
                    key_path="project.name",
                )
            )

    if "version" not in project and "version" not in dynamic:
        diagnostics.append(
            Diagnostic(
                rule_id="pep621-metadata",
                severity=Severity.ERROR,
                message=(
                    "[project] must have 'version' field"
                    " or list it in 'dynamic' (PEP 621)."
                ),
                key_path="project.version",
            )
        )

    # Validate version format if present
    if "version" in project:
        version = project["version"]
        if not isinstance(version, str):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="project.version must be a string.",
                    key_path="project.version",
                )
            )

    # Check for unknown keys
    for key in project:
        if key not in _PEP621_KEYS:
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.WARNING,
                    message=(
                        f"Unknown key '{key}' in [project]."
                        " Valid PEP 621 keys:"
                        f" {', '.join(sorted(_PEP621_KEYS))}."
                    ),
                    key_path=f"project.{key}",
                )
            )

    # Validate 'dynamic' field
    if "dynamic" in project:
        if not isinstance(dynamic, list):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="project.dynamic must be a list of strings.",
                    key_path="project.dynamic",
                )
            )
        elif "name" in dynamic:
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="'name' cannot be listed in project.dynamic (PEP 621).",
                    key_path="project.dynamic",
                )
            )

    # Validate requires-python
    if "requires-python" in project:
        rp = project["requires-python"]
        if not isinstance(rp, str):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="project.requires-python must be a string.",
                    key_path="project.requires-python",
                )
            )

    # Validate authors/maintainers structure
    for field in ("authors", "maintainers"):
        if field in project:
            entries = project[field]
            if not isinstance(entries, list):
                diagnostics.append(
                    Diagnostic(
                        rule_id="pep621-metadata",
                        severity=Severity.ERROR,
                        message=f"project.{field} must be a list of tables.",
                        key_path=f"project.{field}",
                    )
                )
            else:
                for i, entry in enumerate(entries):
                    if not isinstance(entry, dict):
                        diagnostics.append(
                            Diagnostic(
                                rule_id="pep621-metadata",
                                severity=Severity.ERROR,
                                message=(
                                    f"project.{field}[{i}] must be"
                                    " a table with 'name'"
                                    " and/or 'email'."
                                ),
                                key_path=f"project.{field}[{i}]",
                            )
                        )
                    else:
                        valid_keys = {"name", "email"}
                        for k in entry:
                            if k not in valid_keys:
                                diagnostics.append(
                                    Diagnostic(
                                        rule_id="pep621-metadata",
                                        severity=Severity.WARNING,
                                        message=(
                                            f"Unknown key '{k}' in"
                                            f" project.{field}[{i}]."
                                            " Expected 'name'"
                                            " or 'email'."
                                        ),
                                        key_path=f"project.{field}[{i}].{k}",
                                    )
                                )

    # Validate dependencies is a list of strings
    if "dependencies" in project:
        deps = project["dependencies"]
        if not isinstance(deps, list):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="project.dependencies must be a list of strings.",
                    key_path="project.dependencies",
                )
            )

    # Validate optional-dependencies
    if "optional-dependencies" in project:
        opt = project["optional-dependencies"]
        if not isinstance(opt, dict):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep621-metadata",
                    severity=Severity.ERROR,
                    message="project.optional-dependencies must be a table of lists.",
                    key_path="project.optional-dependencies",
                )
            )
        else:
            for group_name, group_deps in opt.items():
                if not isinstance(group_deps, list):
                    diagnostics.append(
                        Diagnostic(
                            rule_id="pep621-metadata",
                            severity=Severity.ERROR,
                            message=(
                                "project.optional-dependencies"
                                f".{group_name} must be a list."
                            ),
                            key_path=f"project.optional-dependencies.{group_name}",
                        )
                    )

    return diagnostics


@register_rule("pep735-dependency-groups")
def check_pep735_dependency_groups(data: dict[str, Any]) -> list[Diagnostic]:
    """PEP 735: Validate [dependency-groups] table."""
    diagnostics: list[Diagnostic] = []
    dep_groups = data.get("dependency-groups")

    if dep_groups is None:
        return diagnostics

    if not isinstance(dep_groups, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="pep735-dependency-groups",
                severity=Severity.ERROR,
                message="[dependency-groups] must be a table.",
                key_path="dependency-groups",
            )
        )
        return diagnostics

    for group_name, group_value in dep_groups.items():
        if not isinstance(group_value, list):
            diagnostics.append(
                Diagnostic(
                    rule_id="pep735-dependency-groups",
                    severity=Severity.ERROR,
                    message=f"dependency-groups.{group_name} must be a list.",
                    key_path=f"dependency-groups.{group_name}",
                )
            )
            continue

        for i, item in enumerate(group_value):
            if isinstance(item, str):
                continue
            if isinstance(item, dict):
                # Include group reference: {include-group = "name"}
                if "include-group" in item:
                    ref = item["include-group"]
                    if ref not in dep_groups:
                        diagnostics.append(
                            Diagnostic(
                                rule_id="pep735-dependency-groups",
                                severity=Severity.ERROR,
                                message=(
                                    f"dependency-groups.{group_name}[{i}]"
                                    f" references unknown group '{ref}'."
                                ),
                                key_path=f"dependency-groups.{group_name}[{i}]",
                            )
                        )
                else:
                    diagnostics.append(
                        Diagnostic(
                            rule_id="pep735-dependency-groups",
                            severity=Severity.WARNING,
                            message=(
                                f"dependency-groups.{group_name}[{i}]"
                                " is a table but missing"
                                " 'include-group' key."
                            ),
                            key_path=f"dependency-groups.{group_name}[{i}]",
                        )
                    )
            else:
                diagnostics.append(
                    Diagnostic(
                        rule_id="pep735-dependency-groups",
                        severity=Severity.ERROR,
                        message=(
                            f"dependency-groups.{group_name}[{i}]"
                            " must be a string or"
                            " include-group table."
                        ),
                        key_path=f"dependency-groups.{group_name}[{i}]",
                    )
                )

    return diagnostics
