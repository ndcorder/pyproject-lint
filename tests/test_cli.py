"""Integration tests for CLI commands."""

from click.testing import CliRunner

from pyproject_lint.cli import main


def _write_pyproject(tmp_path, content):
    f = tmp_path / "pyproject.toml"
    f.write_text(content)
    return str(f)


def test_check_valid(tmp_path):
    path = _write_pyproject(
        tmp_path,
        """
[project]
name = "foo"
version = "1.0.0"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
""",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["check", path])
    assert result.exit_code == 0
    assert "No issues found" in result.output


def test_check_missing_name(tmp_path):
    path = _write_pyproject(
        tmp_path,
        """
[project]
version = "1.0.0"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
""",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["check", path])
    assert result.exit_code == 1


def test_check_json_format(tmp_path):
    path = _write_pyproject(
        tmp_path,
        """
[project]
name = "foo"
version = "1.0.0"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
""",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["check", path, "--format", "json"])
    assert result.exit_code == 0
    import json

    output = json.loads(result.output)
    assert "diagnostics" in output
    assert "summary" in output


def test_check_file_not_found(tmp_path):
    runner = CliRunner()
    result = runner.invoke(main, ["check", str(tmp_path / "nonexistent.toml")])
    assert result.exit_code == 1


def test_check_with_backend(tmp_path):
    path = _write_pyproject(
        tmp_path,
        """
[project]
name = "foo"
version = "1.0.0"

[build-system]
requires = ["setuptools"]
build-backend = "setuptools.build_meta"
""",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["check", path, "--backend", "setuptools"])
    assert result.exit_code == 0


def test_fix_dry_run(tmp_path):
    path = _write_pyproject(
        tmp_path,
        """
[project]
name = "foo"
version = "1.0.0"
dependencies = ["zlib>=1.0", "aiohttp>=3.0"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
""",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["fix", path, "--dry-run"])
    assert result.exit_code == 0


def test_fix_applies(tmp_path):
    path = _write_pyproject(
        tmp_path,
        """
[project]
name = "foo"
version = "1.0.0"
dependencies = ["zlib>=1.0", "aiohttp>=3.0"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
""",
    )
    runner = CliRunner()
    result = runner.invoke(main, ["fix", path])
    # Should succeed (sort fix applied)
    assert result.exit_code == 0


def test_version():
    runner = CliRunner()
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
