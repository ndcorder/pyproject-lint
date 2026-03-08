"""Backend-specific validation rules (setuptools, poetry, hatch, uv)."""

from __future__ import annotations

from typing import Any

from pyproject_lint.models import Diagnostic, Severity
from pyproject_lint.registry import detect_backend, register_rule

# Valid tool.setuptools keys
_SETUPTOOLS_KEYS = {
    "packages",
    "package-dir",
    "package-data",
    "py-modules",
    "ext-modules",
    "data-files",
    "zip-safe",
    "eager-resources",
    "install-requires",
    "extras-require",
    "python-requires",
    "setup-requires",
    "dependency-links",
    "namespace-packages",
    "include-package-data",
    "exclude-package-data",
    "license-files",
    "dynamic",
}

# Valid tool.poetry top-level keys
_POETRY_KEYS = {
    "name",
    "version",
    "description",
    "license",
    "authors",
    "maintainers",
    "readme",
    "homepage",
    "repository",
    "documentation",
    "keywords",
    "classifiers",
    "packages",
    "include",
    "exclude",
    "dependencies",
    "dev-dependencies",
    "extras",
    "scripts",
    "plugins",
    "urls",
    "source",
    "group",
}

# Valid tool.hatch top-level keys
_HATCH_KEYS = {
    "version",
    "build",
    "envs",
    "metadata",
    "publish",
}

# Valid tool.uv top-level keys
_UV_KEYS = {
    "sources",
    "dev-dependencies",
    "managed",
    "package",
    "pip",
    "index",
    "index-url",
    "extra-index-url",
    "find-links",
    "no-index",
    "constraint-dependencies",
    "override-dependencies",
    "environments",
    "workspace",
    "default-groups",
    "required-environments",
    "conflicts",
    "dependency-metadata",
    "cache-keys",
    "no-build-isolation",
    "no-build-isolation-package",
    "no-build",
    "no-binary",
}


@register_rule("backend-setuptools")
def check_setuptools(data: dict[str, Any]) -> list[Diagnostic]:
    """Validate [tool.setuptools] section."""
    diagnostics: list[Diagnostic] = []
    backend = detect_backend(data)
    if backend != "setuptools":
        return diagnostics

    tool = data.get("tool", {})
    setuptools = tool.get("setuptools")
    if setuptools is None:
        return diagnostics

    if not isinstance(setuptools, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="backend-setuptools",
                severity=Severity.ERROR,
                message="[tool.setuptools] must be a table.",
                key_path="tool.setuptools",
            )
        )
        return diagnostics

    for key in setuptools:
        if key not in _SETUPTOOLS_KEYS:
            diagnostics.append(
                Diagnostic(
                    rule_id="backend-setuptools",
                    severity=Severity.WARNING,
                    message=f"Unknown key '{key}' in [tool.setuptools].",
                    key_path=f"tool.setuptools.{key}",
                )
            )

    # Deprecated: namespace-packages
    if "namespace-packages" in setuptools:
        diagnostics.append(
            Diagnostic(
                rule_id="backend-setuptools",
                severity=Severity.WARNING,
                message=(
                    "'namespace-packages' is deprecated."
                    " Use implicit namespace packages instead."
                ),
                key_path="tool.setuptools.namespace-packages",
            )
        )

    return diagnostics


@register_rule("backend-poetry")
def check_poetry(data: dict[str, Any]) -> list[Diagnostic]:
    """Validate [tool.poetry] section."""
    diagnostics: list[Diagnostic] = []
    backend = detect_backend(data)
    if backend != "poetry":
        return diagnostics

    tool = data.get("tool", {})
    poetry = tool.get("poetry")
    if poetry is None:
        diagnostics.append(
            Diagnostic(
                rule_id="backend-poetry",
                severity=Severity.WARNING,
                message="Poetry backend detected but no [tool.poetry] section found.",
                key_path="tool.poetry",
            )
        )
        return diagnostics

    if not isinstance(poetry, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="backend-poetry",
                severity=Severity.ERROR,
                message="[tool.poetry] must be a table.",
                key_path="tool.poetry",
            )
        )
        return diagnostics

    for key in poetry:
        if key not in _POETRY_KEYS:
            diagnostics.append(
                Diagnostic(
                    rule_id="backend-poetry",
                    severity=Severity.WARNING,
                    message=f"Unknown key '{key}' in [tool.poetry].",
                    key_path=f"tool.poetry.{key}",
                )
            )

    return diagnostics


@register_rule("backend-hatch")
def check_hatch(data: dict[str, Any]) -> list[Diagnostic]:
    """Validate [tool.hatch] section."""
    diagnostics: list[Diagnostic] = []
    backend = detect_backend(data)
    if backend != "hatch":
        return diagnostics

    tool = data.get("tool", {})
    hatch = tool.get("hatch")
    if hatch is None:
        return diagnostics

    if not isinstance(hatch, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="backend-hatch",
                severity=Severity.ERROR,
                message="[tool.hatch] must be a table.",
                key_path="tool.hatch",
            )
        )
        return diagnostics

    for key in hatch:
        if key not in _HATCH_KEYS:
            diagnostics.append(
                Diagnostic(
                    rule_id="backend-hatch",
                    severity=Severity.WARNING,
                    message=f"Unknown key '{key}' in [tool.hatch].",
                    key_path=f"tool.hatch.{key}",
                )
            )

    return diagnostics


@register_rule("backend-uv")
def check_uv(data: dict[str, Any]) -> list[Diagnostic]:
    """Validate [tool.uv] section."""
    diagnostics: list[Diagnostic] = []

    tool = data.get("tool", {})
    uv = tool.get("uv")
    if uv is None:
        return diagnostics

    if not isinstance(uv, dict):
        diagnostics.append(
            Diagnostic(
                rule_id="backend-uv",
                severity=Severity.ERROR,
                message="[tool.uv] must be a table.",
                key_path="tool.uv",
            )
        )
        return diagnostics

    for key in uv:
        if key not in _UV_KEYS:
            diagnostics.append(
                Diagnostic(
                    rule_id="backend-uv",
                    severity=Severity.WARNING,
                    message=f"Unknown key '{key}' in [tool.uv].",
                    key_path=f"tool.uv.{key}",
                )
            )

    # Deprecated: dev-dependencies (use dependency-groups instead)
    if "dev-dependencies" in uv:
        diagnostics.append(
            Diagnostic(
                rule_id="backend-uv",
                severity=Severity.WARNING,
                message=(
                    "tool.uv.dev-dependencies is deprecated."
                    " Use [dependency-groups] instead (PEP 735)."
                ),
                key_path="tool.uv.dev-dependencies",
            )
        )

    return diagnostics
