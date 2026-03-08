"""Tests for parser module."""

import pytest

from pyproject_lint.parser import ParseError, load_toml, load_toml_string


def test_load_toml_string_valid():
    data = load_toml_string('[project]\nname = "foo"')
    assert data["project"]["name"] == "foo"


def test_load_toml_string_invalid():
    with pytest.raises(ParseError, match="Invalid TOML"):
        load_toml_string("not valid toml [[[")


def test_load_toml_file_not_found(tmp_path):
    with pytest.raises(ParseError, match="File not found"):
        load_toml(tmp_path / "nonexistent.toml")


def test_load_toml_file_valid(tmp_path):
    f = tmp_path / "pyproject.toml"
    f.write_text('[project]\nname = "test"')
    data = load_toml(f)
    assert data["project"]["name"] == "test"


def test_load_toml_file_invalid(tmp_path):
    f = tmp_path / "pyproject.toml"
    f.write_text("invalid [[[")
    with pytest.raises(ParseError, match="Invalid TOML"):
        load_toml(f)
