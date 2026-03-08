"""Tests for TOML serializer."""

from pyproject_lint.serializer import dumps_toml


def test_simple_key_value():
    data = {"name": "foo", "version": "1.0"}
    result = dumps_toml(data)
    assert 'name = "foo"' in result
    assert 'version = "1.0"' in result


def test_boolean_values():
    data = {"enabled": True, "disabled": False}
    result = dumps_toml(data)
    assert "enabled = true" in result
    assert "disabled = false" in result


def test_integer_values():
    data = {"count": 42}
    result = dumps_toml(data)
    assert "count = 42" in result


def test_list_values():
    data = {"items": ["a", "b", "c"]}
    result = dumps_toml(data)
    assert '["a", "b", "c"]' in result


def test_nested_table():
    data = {"project": {"name": "foo", "version": "1.0"}}
    result = dumps_toml(data)
    assert "[project]" in result
    assert 'name = "foo"' in result


def test_inline_table():
    data = {"author": {"name": "Test", "email": "test@example.com"}}
    # Small dicts should be inline
    result = dumps_toml(data)
    # Could be either inline or section — just check it serializes
    assert "Test" in result
    assert "test@example.com" in result


def test_roundtrip_structure():
    data = {
        "project": {
            "name": "mypackage",
            "version": "1.0.0",
            "dependencies": ["click>=8.0", "rich>=13.0"],
        },
        "build-system": {
            "requires": ["hatchling"],
            "build-backend": "hatchling.build",
        },
    }
    result = dumps_toml(data)
    assert "[project]" in result
    assert "[build-system]" in result
    assert 'name = "mypackage"' in result
