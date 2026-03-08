# pyproject-lint — Project Specification

**1. pyproject-lint**

*A dedicated linter and auto-fixer for pyproject.toml files.*

  --------------------- -------------------------------------------------
  **Language**          Python 3.10+

  **Distribution**      PyPI (pip install pyproject-lint) + pre-commit
                        hook

  **Build Time**        3--5 days

  **License**           MIT

  **Category**          Developer Tooling / Linter
  --------------------- -------------------------------------------------

**Problem**

pyproject.toml is now the universal Python project config (PEP
517/518/621), yet no dedicated tool validates it against PEP standards.
Developers discover misconfigurations only at build time or when
switching between uv, Poetry, Hatch, and setuptools backends. Common
mistakes include deprecated keys, missing required fields, invalid
classifiers, and backend-specific schema violations.

**Solution**

A fast CLI tool that parses pyproject.toml, validates it against all
relevant PEPs and backend-specific schemas, reports clear diagnostics
with fix suggestions, and can auto-fix common issues. Ships as both a
standalone CLI and a pre-commit hook.

**Core Features**

- **PEP validation:** Checks compliance with PEP 517, 518, 621, and 735
  (dependency groups).

- **Backend-specific rules:** Validates [tool.setuptools],
  [tool.poetry], [tool.hatch], and [tool.uv] sections against
  their respective schemas.

- **Auto-fix mode:** Automatically corrects deprecated fields,
  normalizes version specifiers, sorts dependencies, and adds missing
  required keys with sensible defaults.

- **Classifier validation:** Checks classifiers against the PyPI
  classifier database and suggests corrections for typos.

- **Dependency audit:** Flags pinned versions without upper bounds,
  duplicated extras, and circular optional dependencies.

- **Pre-commit integration:** Provides a .pre-commit-hooks.yaml for
  zero-config hook registration.

**Technical Architecture**

Pure Python. Uses tomli/tomllib for parsing, Pydantic for schema
validation, and Rich for terminal output. Backend schemas are defined as
Pydantic models with custom validators. The rule engine is plugin-based:
each rule is a standalone function that receives the parsed TOML and
returns diagnostics. Runs in under 100ms for typical projects.

**CLI / API Surface**

> pyproject-lint check # validate current pyproject.toml
>
> pyproject-lint check --backend uv # force specific backend rules
>
> pyproject-lint fix # auto-fix and write changes
>
> pyproject-lint fix --dry-run # show what would change
>
> pyproject-lint check --format json # machine-readable output

**Key Dependencies**

- tomli (Python <3.11) or stdlib tomllib

- pydantic >= 2.0

- rich

- click or typer

**Scope Boundaries**

**In scope:** Validation, auto-fix, pre-commit hook, JSON/text output
formats, all major backends.

**Out of scope:** Build execution, dependency resolution, lockfile
generation, IDE plugin.

**Success Criteria**

- Published on PyPI with passing CI

- Listed in pre-commit hook registries

- Correctly validates 50+ real-world pyproject.toml files from popular
  OSS projects

- README includes comparison table vs manual validation