"""Simple TOML serializer for writing back fixed pyproject.toml files."""

from __future__ import annotations

import re
from typing import Any

_BARE_KEY_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _quote_key(key: str) -> str:
    """Quote a TOML key if it contains special characters."""
    if _BARE_KEY_RE.match(key):
        return key
    return f'"{_escape_string(key)}"'


def _escape_string(s: str) -> str:
    """Escape a string for TOML."""
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def _format_value(value: Any, indent: int = 0) -> str:
    """Format a Python value as a TOML value."""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return str(value)
    if isinstance(value, str):
        return f'"{_escape_string(value)}"'
    if isinstance(value, list):
        if not value:
            return "[]"
        # Check if all items are simple (non-dict/list)
        if all(not isinstance(v, (dict, list)) for v in value):
            items = ", ".join(_format_value(v) for v in value)
            formatted = f"[{items}]"
            if len(formatted) <= 80:
                return formatted
        # Multi-line array
        lines = []
        lines.append("[")
        for v in value:
            lines.append(f"{'    ' * (indent + 1)}{_format_value(v, indent + 1)},")
        lines.append(f"{'    ' * indent}]")
        return "\n".join(lines)
    if isinstance(value, dict):
        # Inline table for simple cases
        items = ", ".join(
            f"{_quote_key(k)} = {_format_value(v)}" for k, v in value.items()
        )
        return f"{{{items}}}"
    return str(value)


def _dump_table(
    data: dict[str, Any],
    prefix: str = "",
    lines: list[str] | None = None,
) -> list[str]:
    """Recursively dump a dict as TOML."""
    if lines is None:
        lines = []

    # Separate simple values from sub-tables
    simple_keys = []
    table_keys = []

    for key in data:
        value = data[key]
        if isinstance(value, dict):
            table_keys.append(key)
        else:
            simple_keys.append(key)

    # Write simple key-value pairs
    for key in simple_keys:
        value = data[key]
        formatted = _format_value(value)
        lines.append(f"{_quote_key(key)} = {formatted}")

    # Write sub-tables
    for key in table_keys:
        value = data[key]
        quoted = _quote_key(key)
        full_key = f"{prefix}.{quoted}" if prefix else quoted

        if isinstance(value, dict):
            if lines and lines[-1] != "":
                lines.append("")
            lines.append(f"[{full_key}]")
            _dump_table(value, full_key, lines)

    return lines


def dumps_toml(data: dict[str, Any]) -> str:
    """Serialize a dict to a TOML string."""
    lines = _dump_table(data)
    return "\n".join(lines) + "\n"
