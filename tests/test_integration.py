"""Integration tests: create a project, validate it compiles and parses.

These tests require re2c and tree-sitter-cli to be installed.
They create temporary directories, emit projects, and run the build tools.
"""

import shutil
import subprocess
from pathlib import Path

import pytest

from create_tree_sitter_project.config import ProjectConfig, ScannerKind
from create_tree_sitter_project.emitter import emit_project
from create_tree_sitter_project.validate import validate_project


def _tool_available(name: str) -> bool:
    return shutil.which(name) is not None


needs_re2c = pytest.mark.skipif(
    not _tool_available("re2c"), reason="re2c not installed"
)
needs_tree_sitter = pytest.mark.skipif(
    not _tool_available("tree-sitter"), reason="tree-sitter-cli not installed"
)


class TestRe2cProject:
    """End-to-end: create a re2c project, validate, parse input."""

    @needs_re2c
    @needs_tree_sitter
    def test_create_and_validate(self, tmp_path: Path) -> None:
        cfg = ProjectConfig.create("test_lang")
        output = tmp_path / "tree-sitter-test-lang"
        emit_project(cfg, output)
        validate_project(cfg, output)

        # Verify key generated files exist
        assert (output / "src" / "scanner.c").exists()
        assert (output / "src" / "parser.c").exists()
        assert (output / "src" / "grammar.json").exists()

    @needs_re2c
    @needs_tree_sitter
    def test_parse_simple_input(self, tmp_path: Path) -> None:
        cfg = ProjectConfig.create("test_lang")
        output = tmp_path / "tree-sitter-test-lang"
        emit_project(cfg, output)
        validate_project(cfg, output)

        # The default grammar recognizes identifiers
        result = subprocess.run(
            ["tree-sitter", "parse", "/dev/stdin"],
            input="hello world\n",
            cwd=output,
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert "source_file" in result.stdout
        assert "identifier" in result.stdout


class TestNoScannerProject:
    """End-to-end: create a project without external scanner."""

    @needs_tree_sitter
    def test_create_and_validate(self, tmp_path: Path) -> None:
        cfg = ProjectConfig.create("simple_lang", scanner_kind=ScannerKind.NONE)
        output = tmp_path / "tree-sitter-simple-lang"
        emit_project(cfg, output)
        validate_project(cfg, output)

        assert (output / "src" / "parser.c").exists()
        assert not (output / "src" / "scanner.re").exists()
        assert not (output / "src" / "scanner.c").exists()


class TestPlainCProject:
    """End-to-end: create a project with plain C scanner."""

    @needs_tree_sitter
    def test_create_and_validate(self, tmp_path: Path) -> None:
        cfg = ProjectConfig.create("c_scanner_lang", scanner_kind=ScannerKind.PLAIN_C)
        output = tmp_path / "tree-sitter-c-scanner-lang"
        emit_project(cfg, output)
        validate_project(cfg, output)

        assert (output / "src" / "parser.c").exists()
        assert (output / "src" / "scanner.c").exists()
        assert not (output / "src" / "scanner.re").exists()


class TestCLI:
    """Test the CLI entry point."""

    @needs_re2c
    @needs_tree_sitter
    def test_cli_creates_project(self, tmp_path: Path) -> None:
        from create_tree_sitter_project.cli import main

        output = tmp_path / "my-project"
        result = main(["test_lang", "--output", str(output)])
        assert result == 0
        assert (output / "tree-sitter.json").exists()
        assert (output / "grammar.js").exists()
        assert (output / "src" / "scanner.re").exists()
        assert (output / "src" / "parser.c").exists()

    def test_cli_rejects_bad_name(self) -> None:
        from create_tree_sitter_project.cli import main

        result = main(["BAD-NAME", "--no-validate"])
        assert result == 1
