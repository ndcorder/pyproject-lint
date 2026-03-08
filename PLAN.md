# pyproject-lint — Implementation Plan

## Architecture Decisions

1. **Rule engine**: Each rule is a function decorated with `@register_rule`. Rules receive parsed TOML (dict) and return a list of `Diagnostic` objects. This keeps rules decoupled and testable.

2. **Diagnostic model**: Pydantic model with fields: `rule_id`, `severity` (error/warning/info), `message`, `key_path` (dotted string like `project.name`), and optional `fix` (a callable that transforms the TOML dict).

3. **TOML parsing**: Use `tomllib` (3.11+) with `tomli` fallback. For writing fixed TOML back, we do string-level patching to preserve formatting where possible, falling back to full rewrite via a simple TOML serializer.

4. **CLI**: Click with two commands: `check` and `fix`. Output formats: text (rich) and json.

5. **Backend detection**: Auto-detect from `[build-system].build-backend` value, with `--backend` CLI override.

## Implementation Tasks (ordered)

### Layer 1: Core Infrastructure
- [x] T01: `models.py` — Severity enum, Diagnostic model, LintResult container
- [x] T02: `parser.py` — TOML loading with tomli/tomllib, error handling
- [x] T03: `registry.py` — Rule registry, `@register_rule` decorator, rule runner

### Layer 2: PEP Validation Rules
- [x] T04: `rules/pep.py` — PEP 517/518: build-system table validation
- [x] T05: `rules/pep.py` — PEP 621: project metadata validation (name, version, etc.)
- [x] T06: `rules/pep.py` — PEP 735: dependency-groups validation

### Layer 3: Backend-Specific Rules
- [x] T07: `rules/backend.py` — Backend detection logic
- [x] T08: `rules/backend.py` — setuptools rules (packages, package-dir, etc.)
- [x] T09: `rules/backend.py` — poetry rules (tool.poetry section)
- [x] T10: `rules/backend.py` — hatch rules (tool.hatch section)
- [x] T11: `rules/backend.py` — uv rules (tool.uv section)

### Layer 4: Classifier & Dependency Rules
- [x] T12: `rules/classifiers.py` — Validate classifiers against known list, suggest corrections
- [x] T13: `rules/dependencies.py` — Pinned versions, duplicate extras, circular optional deps

### Layer 5: Auto-Fix
- [x] T14: `fixer.py` — Fix engine: apply fix callables, serialize back to TOML

### Layer 6: CLI
- [x] T15: `cli.py` — `check` command with --backend, --format options
- [x] T16: `cli.py` — `fix` command with --dry-run option
- [x] T17: Output formatting — Rich text reporter, JSON reporter

### Layer 7: Tests
- [x] T18: Unit tests for models, parser, registry
- [x] T19: Unit tests for each rule module
- [x] T20: Integration tests for CLI commands
- [x] T21: Edge case tests (empty files, malformed TOML, etc.)

### Layer 8: Polish & Release
- [x] T22: Pre-commit hooks config
- [x] T23: CI workflow
- [x] T24: README with full documentation
