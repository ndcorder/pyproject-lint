"""Tests for dependency audit rules."""

from pyproject_lint.models import Severity
from pyproject_lint.rules.dependencies import check_dependencies


def test_no_dependencies():
    data = {"project": {}}
    diags = check_dependencies(data)
    assert len(diags) == 0


def test_valid_dependencies():
    data = {
        "project": {
            "dependencies": [
                "click>=8.0",
                "pydantic>=2.0",
                "rich>=13.0",
            ]
        }
    }
    diags = check_dependencies(data)
    assert len(diags) == 0


def test_pinned_dependency():
    data = {"project": {"dependencies": ["requests==2.28.0"]}}
    diags = check_dependencies(data)
    assert any("exact pinning" in d.message for d in diags)


def test_pinned_with_upper_bound_ok():
    data = {"project": {"dependencies": ["requests>=2.28.0"]}}
    diags = check_dependencies(data)
    assert not any("pinning" in d.message for d in diags)


def test_duplicate_dependency():
    data = {
        "project": {
            "dependencies": [
                "requests>=2.0",
                "requests>=2.1",
            ]
        }
    }
    diags = check_dependencies(data)
    assert any("Duplicate" in d.message for d in diags)


def test_unsorted_dependencies():
    data = {
        "project": {
            "dependencies": [
                "zlib>=1.0",
                "aiohttp>=3.0",
            ]
        }
    }
    diags = check_dependencies(data)
    assert any("not sorted" in d.message for d in diags)
    # Should be fixable
    fixable = [d for d in diags if d.fix is not None]
    assert len(fixable) == 1


def test_sort_fix():
    data = {
        "project": {
            "dependencies": [
                "zlib>=1.0",
                "aiohttp>=3.0",
            ]
        }
    }
    diags = check_dependencies(data)
    fix_diag = next(d for d in diags if d.fix is not None)
    fixed = fix_diag.fix(data)
    assert fixed["project"]["dependencies"] == [
        "aiohttp>=3.0",
        "zlib>=1.0",
    ]


def test_duplicate_in_optional_deps():
    data = {
        "project": {
            "dependencies": [],
            "optional-dependencies": {
                "test": ["pytest>=7.0", "pytest>=7.1"],
            },
        }
    }
    diags = check_dependencies(data)
    assert any("Duplicate" in d.message and "test" in d.message for d in diags)
