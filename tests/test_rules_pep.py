"""Tests for PEP validation rules."""

from pyproject_lint.models import Severity
from pyproject_lint.rules.pep import (
    check_pep517_build_system,
    check_pep621_metadata,
    check_pep735_dependency_groups,
)


# --- PEP 517/518 build-system tests ---


def test_build_system_missing():
    diags = check_pep517_build_system({})
    assert len(diags) == 1
    assert diags[0].severity == Severity.WARNING
    assert "Missing [build-system]" in diags[0].message


def test_build_system_valid():
    data = {
        "build-system": {
            "requires": ["setuptools"],
            "build-backend": "setuptools.build_meta",
        }
    }
    diags = check_pep517_build_system(data)
    assert len(diags) == 0


def test_build_system_missing_requires():
    data = {"build-system": {"build-backend": "setuptools.build_meta"}}
    diags = check_pep517_build_system(data)
    assert any("requires" in d.message for d in diags)


def test_build_system_missing_backend():
    data = {"build-system": {"requires": ["setuptools"]}}
    diags = check_pep517_build_system(data)
    assert any("build-backend" in d.message for d in diags)


def test_build_system_requires_not_list():
    data = {
        "build-system": {
            "requires": "setuptools",
            "build-backend": "setuptools.build_meta",
        }
    }
    diags = check_pep517_build_system(data)
    assert any("list" in d.message for d in diags)


# --- PEP 621 metadata tests ---


def test_metadata_no_project():
    diags = check_pep621_metadata({})
    assert len(diags) == 0


def test_metadata_valid_minimal():
    data = {"project": {"name": "foo", "version": "1.0.0"}}
    diags = check_pep621_metadata(data)
    assert len(diags) == 0


def test_metadata_missing_name():
    data = {"project": {"version": "1.0.0"}}
    diags = check_pep621_metadata(data)
    assert any("name" in d.message for d in diags)


def test_metadata_missing_version():
    data = {"project": {"name": "foo"}}
    diags = check_pep621_metadata(data)
    assert any("version" in d.message for d in diags)


def test_metadata_version_in_dynamic():
    data = {"project": {"name": "foo", "dynamic": ["version"]}}
    diags = check_pep621_metadata(data)
    # No error about missing version
    assert not any(
        d.severity == Severity.ERROR and "version" in d.message for d in diags
    )


def test_metadata_name_in_dynamic():
    data = {"project": {"name": "foo", "version": "1.0", "dynamic": ["name"]}}
    diags = check_pep621_metadata(data)
    assert any("'name' cannot be listed in project.dynamic" in d.message for d in diags)


def test_metadata_unknown_key():
    data = {"project": {"name": "foo", "version": "1.0", "bogus": "value"}}
    diags = check_pep621_metadata(data)
    assert any("Unknown key 'bogus'" in d.message for d in diags)


def test_metadata_invalid_name():
    data = {"project": {"name": "foo bar", "version": "1.0"}}
    diags = check_pep621_metadata(data)
    assert any("may not be a valid package name" in d.message for d in diags)


def test_metadata_authors_valid():
    data = {
        "project": {
            "name": "foo",
            "version": "1.0",
            "authors": [{"name": "Test", "email": "test@example.com"}],
        }
    }
    diags = check_pep621_metadata(data)
    assert len(diags) == 0


def test_metadata_authors_unknown_key():
    data = {
        "project": {
            "name": "foo",
            "version": "1.0",
            "authors": [{"name": "Test", "url": "http://example.com"}],
        }
    }
    diags = check_pep621_metadata(data)
    assert any("Unknown key 'url'" in d.message for d in diags)


# --- PEP 735 dependency-groups tests ---


def test_dep_groups_none():
    diags = check_pep735_dependency_groups({})
    assert len(diags) == 0


def test_dep_groups_valid():
    data = {"dependency-groups": {"dev": ["pytest", "ruff"]}}
    diags = check_pep735_dependency_groups(data)
    assert len(diags) == 0


def test_dep_groups_valid_include():
    data = {
        "dependency-groups": {
            "test": ["pytest"],
            "dev": ["ruff", {"include-group": "test"}],
        }
    }
    diags = check_pep735_dependency_groups(data)
    assert len(diags) == 0


def test_dep_groups_invalid_include_ref():
    data = {
        "dependency-groups": {
            "dev": [{"include-group": "nonexistent"}],
        }
    }
    diags = check_pep735_dependency_groups(data)
    assert any("unknown group 'nonexistent'" in d.message for d in diags)


def test_dep_groups_not_list():
    data = {"dependency-groups": {"dev": "pytest"}}
    diags = check_pep735_dependency_groups(data)
    assert any("must be a list" in d.message for d in diags)
