# Changelog

## 0.1.0 — 2026-03-07

Initial release of pyproject-lint.

### New Features

- **PEP validation**: Checks your `pyproject.toml` against PEP 517, 518, 621, and 735 standards. Catches missing required fields, invalid types, and unknown keys before your build tool does.

- **Backend-specific rules**: Validates `[tool.setuptools]`, `[tool.poetry]`, `[tool.hatch]`, and `[tool.uv]` sections against their known schemas. Flags deprecated keys like `namespace-packages` and `tool.uv.dev-dependencies`.

- **Auto-fix mode**: Run `pyproject-lint fix` to automatically sort dependencies, correct classifier typos, and apply other safe fixes. Use `--dry-run` to preview changes first.

- **Classifier validation**: Checks every classifier against the official PyPI trove classifier database. Detects typos and suggests the closest match.

- **Dependency audit**: Flags exact-pinned versions (`==`) that limit flexibility, catches duplicate dependencies, and reports unsorted dependency lists (with auto-fix).

- **JSON output**: Use `--format json` for machine-readable diagnostics, suitable for CI pipelines and editor integrations.

- **Pre-commit integration**: Ships with `.pre-commit-hooks.yaml` for zero-config hook registration in any project.

### CLI Commands

```bash
pyproject-lint check                    # Validate pyproject.toml
pyproject-lint check --backend uv       # Force specific backend rules
pyproject-lint check --format json      # Machine-readable output
pyproject-lint fix                      # Auto-fix and write changes
pyproject-lint fix --dry-run            # Preview fixes without writing
```
