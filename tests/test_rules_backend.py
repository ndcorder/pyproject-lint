"""Tests for backend-specific rules."""

from pyproject_lint.models import Severity
from pyproject_lint.rules.backend import (
    check_hatch,
    check_poetry,
    check_setuptools,
    check_uv,
)


# --- Setuptools tests ---


def test_setuptools_not_setuptools_backend():
    data = {"build-system": {"build-backend": "hatchling.build"}}
    diags = check_setuptools(data)
    assert len(diags) == 0


def test_setuptools_valid():
    data = {
        "build-system": {"build-backend": "setuptools.build_meta"},
        "tool": {"setuptools": {"packages": ["mypackage"]}},
    }
    diags = check_setuptools(data)
    assert len(diags) == 0


def test_setuptools_unknown_key():
    data = {
        "build-system": {"build-backend": "setuptools.build_meta"},
        "tool": {"setuptools": {"unknown_key": True}},
    }
    diags = check_setuptools(data)
    assert any("Unknown key" in d.message for d in diags)


def test_setuptools_deprecated_namespace():
    data = {
        "build-system": {"build-backend": "setuptools.build_meta"},
        "tool": {"setuptools": {"namespace-packages": ["ns"]}},
    }
    diags = check_setuptools(data)
    assert any("deprecated" in d.message.lower() for d in diags)


# --- Poetry tests ---


def test_poetry_not_poetry_backend():
    data = {"build-system": {"build-backend": "setuptools.build_meta"}}
    diags = check_poetry(data)
    assert len(diags) == 0


def test_poetry_missing_section():
    data = {"build-system": {"build-backend": "poetry.core.masonry.api"}}
    diags = check_poetry(data)
    assert any("no [tool.poetry] section" in d.message for d in diags)


def test_poetry_valid():
    data = {
        "build-system": {"build-backend": "poetry.core.masonry.api"},
        "tool": {
            "poetry": {
                "name": "mypackage",
                "version": "1.0.0",
                "description": "A package",
            }
        },
    }
    diags = check_poetry(data)
    assert len(diags) == 0


# --- Hatch tests ---


def test_hatch_not_hatch_backend():
    data = {"build-system": {"build-backend": "setuptools.build_meta"}}
    diags = check_hatch(data)
    assert len(diags) == 0


def test_hatch_valid():
    data = {
        "build-system": {"build-backend": "hatchling.build"},
        "tool": {"hatch": {"version": {"source": "vcs"}}},
    }
    diags = check_hatch(data)
    assert len(diags) == 0


def test_hatch_unknown_key():
    data = {
        "build-system": {"build-backend": "hatchling.build"},
        "tool": {"hatch": {"unknown": True}},
    }
    diags = check_hatch(data)
    assert any("Unknown key" in d.message for d in diags)


# --- UV tests ---


def test_uv_no_section():
    data = {}
    diags = check_uv(data)
    assert len(diags) == 0


def test_uv_valid():
    data = {"tool": {"uv": {"sources": {}}}}
    diags = check_uv(data)
    assert len(diags) == 0


def test_uv_unknown_key():
    data = {"tool": {"uv": {"bogus": True}}}
    diags = check_uv(data)
    assert any("Unknown key" in d.message for d in diags)


def test_uv_deprecated_dev_deps():
    data = {"tool": {"uv": {"dev-dependencies": ["pytest"]}}}
    diags = check_uv(data)
    assert any("deprecated" in d.message.lower() for d in diags)
