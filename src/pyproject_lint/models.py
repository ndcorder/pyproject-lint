"""Diagnostic models and types for pyproject-lint."""

from __future__ import annotations

import enum
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, Field


class Severity(str, enum.Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


class Diagnostic(BaseModel):
    """A single lint diagnostic."""

    rule_id: str
    severity: Severity
    message: str
    key_path: str = ""
    fix: Callable[[dict[str, Any]], dict[str, Any]] | None = None

    model_config = {"arbitrary_types_allowed": True}

    def to_dict(self) -> dict[str, str]:
        return {
            "rule_id": self.rule_id,
            "severity": self.severity.value,
            "message": self.message,
            "key_path": self.key_path,
        }


class LintResult(BaseModel):
    """Collection of diagnostics from a lint run."""

    diagnostics: list[Diagnostic] = Field(default_factory=list)

    @property
    def has_errors(self) -> bool:
        return any(d.severity == Severity.ERROR for d in self.diagnostics)

    @property
    def error_count(self) -> int:
        return sum(1 for d in self.diagnostics if d.severity == Severity.ERROR)

    @property
    def warning_count(self) -> int:
        return sum(1 for d in self.diagnostics if d.severity == Severity.WARNING)

    @property
    def fixable_count(self) -> int:
        return sum(1 for d in self.diagnostics if d.fix is not None)

    def add(self, diagnostic: Diagnostic) -> None:
        self.diagnostics.append(diagnostic)

    def merge(self, other: LintResult) -> None:
        self.diagnostics.extend(other.diagnostics)
