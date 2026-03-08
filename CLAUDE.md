# pyproject-lint — Project Conventions

## Project Structure
```
src/pyproject_lint/       # Main package
  cli.py                  # Click CLI entry point
  models.py               # Pydantic models & diagnostic types
  parser.py               # TOML parsing with tomli/tomllib
  fixer.py                # Auto-fix logic
  registry.py             # Rule registry (plugin system)
  rules/                  # Rule implementations
    __init__.py
    pep.py                # PEP 517/518/621/735 rules
    backend.py            # Backend-specific rules (setuptools, poetry, hatch, uv)
    classifiers.py        # Classifier validation
    dependencies.py       # Dependency audit rules
tests/                    # pytest tests
```

## Coding Style
- Python 3.10+ — use `X | Y` union syntax, `match` statements where appropriate
- Ruff for linting and formatting (line-length=88)
- Type hints on all public functions
- No docstrings on private helpers unless logic is non-obvious
- Imports: stdlib → third-party → local, enforced by ruff isort

## Commit Format
- `feat:` new feature
- `fix:` bug fix
- `test:` test additions/changes
- `docs:` documentation
- `refactor:` code restructuring
- `chore:` tooling/config changes

## Test Patterns
- Tests live in `tests/` mirroring `src/` structure
- Use `tmp_path` fixture for file-based tests
- Test rule functions directly with dict input (parsed TOML)
- Integration tests invoke CLI via `click.testing.CliRunner`

## Architecture
- Rules are functions: `(dict) -> list[Diagnostic]`
- Rules register via `@register_rule` decorator
- Diagnostics carry severity (error/warning/info), message, key path, and optional fix
- Fixes are callables: `(dict) -> dict` that transform the TOML data
