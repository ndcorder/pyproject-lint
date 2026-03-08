"""TOML parsing for pyproject.toml files."""

from __future__ import annotations

import sys
from pathlib import Path

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib


class ParseError(Exception):
    """Raised when the TOML file cannot be parsed."""


def load_toml(path: Path) -> dict:
    """Load and parse a pyproject.toml file."""
    if not path.exists():
        raise ParseError(f"File not found: {path}")
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        raise ParseError(f"Invalid TOML: {e}") from e


def load_toml_string(content: str) -> dict:
    """Parse TOML from a string."""
    try:
        return tomllib.loads(content)
    except tomllib.TOMLDecodeError as e:
        raise ParseError(f"Invalid TOML: {e}") from e
