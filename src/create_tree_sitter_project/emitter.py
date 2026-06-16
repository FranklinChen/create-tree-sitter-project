"""File emitter: writes template output to the project directory.

The emitter is the only module that performs file I/O.  Templates
produce strings; the emitter writes them to disk.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from create_tree_sitter_project.config import ProjectConfig, ScannerKind
from create_tree_sitter_project.errors import EmitError
from create_tree_sitter_project.templates.build import (
    render_makefile,
    render_package_json,
)
from create_tree_sitter_project.templates.core import (
    render_grammar_js,
    render_tree_sitter_json,
)
from create_tree_sitter_project.templates.git import (
    render_editorconfig,
    render_gitattributes,
    render_gitignore,
)
from create_tree_sitter_project.templates.scanner import (
    render_scanner_c,
    render_scanner_re,
)


@dataclass(frozen=True)
class EmittedFile:
    """A file that was written, with its relative path and byte count."""

    relative_path: str
    size: int


def _write_file(root: Path, relative: str, content: str) -> EmittedFile:
    """Write content to root/relative, creating parent directories."""
    target = root / relative
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    except OSError as e:
        raise EmitError(path=str(target), detail=str(e)) from e
    return EmittedFile(relative_path=relative, size=len(content.encode("utf-8")))


def emit_project(cfg: ProjectConfig, output_dir: Path) -> list[EmittedFile]:
    """Write all skeleton files to output_dir.

    Returns the list of files written.
    Does NOT run tree-sitter generate or re2c; that's the validator's job.
    """
    emitted: list[EmittedFile] = []

    # Tier 1: Core (always needed)
    emitted.append(
        _write_file(output_dir, "tree-sitter.json", render_tree_sitter_json(cfg))
    )
    emitted.append(_write_file(output_dir, "grammar.js", render_grammar_js(cfg)))

    # Tier 2: Build + VCS
    emitted.append(_write_file(output_dir, "Makefile", render_makefile(cfg)))
    emitted.append(_write_file(output_dir, "package.json", render_package_json(cfg)))
    emitted.append(_write_file(output_dir, ".gitignore", render_gitignore(cfg)))
    emitted.append(_write_file(output_dir, ".gitattributes", render_gitattributes(cfg)))
    emitted.append(_write_file(output_dir, ".editorconfig", render_editorconfig(cfg)))

    # Tier 3: Test corpus placeholder
    emitted.append(_write_file(output_dir, "test/corpus/.gitkeep", ""))

    # Tier 4: External scanner (if applicable)
    match cfg.scanner_kind:
        case ScannerKind.RE2C:
            emitted.append(
                _write_file(output_dir, "src/scanner.re", render_scanner_re(cfg))
            )
        case ScannerKind.PLAIN_C:
            emitted.append(
                _write_file(output_dir, "src/scanner.c", render_scanner_c(cfg))
            )
        case ScannerKind.NONE:
            pass

    return emitted
