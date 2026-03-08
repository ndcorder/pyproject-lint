"""Auto-fix engine for pyproject-lint."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

from pyproject_lint.models import Diagnostic, LintResult
from pyproject_lint.serializer import dumps_toml


def apply_fixes(
    data: dict[str, Any],
    diagnostics: list[Diagnostic],
) -> tuple[dict[str, Any], int]:
    """Apply all available fixes and return the modified data
    and count of fixes applied."""
    fixed_data = copy.deepcopy(data)
    fix_count = 0

    for diag in diagnostics:
        if diag.fix is not None:
            fixed_data = diag.fix(fixed_data)
            fix_count += 1

    return fixed_data, fix_count


def fix_file(
    path: Path,
    data: dict[str, Any],
    result: LintResult,
    dry_run: bool = False,
) -> tuple[str, int]:
    """Apply fixes and optionally write back to file.

    Returns the fixed TOML string and the number of fixes applied.
    """
    fixed_data, fix_count = apply_fixes(data, result.diagnostics)

    if fix_count == 0:
        return "", 0

    output = dumps_toml(fixed_data)

    if not dry_run:
        path.write_text(output)

    return output, fix_count
