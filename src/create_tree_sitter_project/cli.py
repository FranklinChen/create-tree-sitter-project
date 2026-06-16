"""Command-line interface for create-tree-sitter-project.

Usage:
    create-tree-sitter-project my_lang
    create-tree-sitter-project my_lang --no-scanner --bindings c rust node
    create-tree-sitter-project my_lang --output /tmp/my-project \\
        --description "My language"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from create_tree_sitter_project.config import ProjectConfig, ScannerKind
from create_tree_sitter_project.emitter import emit_project
from create_tree_sitter_project.errors import ConfigError, EmitError, ValidationError
from create_tree_sitter_project.validate import validate_project


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="create-tree-sitter-project",
        description="Generate a tree-sitter grammar project skeleton.",
    )
    parser.add_argument(
        "name",
        help="Grammar name (lowercase, underscores allowed). Example: my_lang",
    )
    parser.add_argument(
        "--scope",
        default=None,
        help="TextMate scope (default: source.{name})",
    )
    parser.add_argument(
        "--file-types",
        nargs="+",
        default=None,
        metavar="EXT",
        help="File extensions (default: [name])",
    )
    parser.add_argument(
        "--description",
        default="A tree-sitter grammar",
        help="One-line description",
    )
    parser.add_argument(
        "--version",
        default="0.1.0",
        help="Semantic version (default: 0.1.0)",
    )
    parser.add_argument(
        "--license",
        default="MIT",
        help="SPDX license identifier (default: MIT)",
    )
    parser.add_argument(
        "--author",
        default=None,
        help="Author name",
    )
    parser.add_argument(
        "--email",
        default=None,
        help="Author email",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Repository URL",
    )

    scanner_group = parser.add_mutually_exclusive_group()
    scanner_group.add_argument(
        "--re2c-scanner",
        action="store_const",
        const=ScannerKind.RE2C,
        dest="scanner_kind",
        help="Include a re2c external scanner (default)",
    )
    scanner_group.add_argument(
        "--scanner",
        action="store_const",
        const=ScannerKind.PLAIN_C,
        dest="scanner_kind",
        help="Include a plain C external scanner",
    )
    scanner_group.add_argument(
        "--no-scanner",
        action="store_const",
        const=ScannerKind.NONE,
        dest="scanner_kind",
        help="No external scanner",
    )
    parser.set_defaults(scanner_kind=ScannerKind.RE2C)

    parser.add_argument(
        "--bindings",
        nargs="+",
        default=None,
        metavar="LANG",
        help="Language bindings to enable (e.g., c rust node python)",
    )
    parser.add_argument(
        "--output",
        default=None,
        metavar="DIR",
        help="Output directory (default: tree-sitter-{name} in current directory)",
    )
    parser.add_argument(
        "--no-validate",
        action="store_true",
        help="Skip the re2c + tree-sitter generate validation step",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns 0 on success, 1 on error."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        cfg = ProjectConfig.create(
            name=args.name,
            scope=args.scope,
            file_types=args.file_types,
            description=args.description,
            version=args.version,
            license=args.license,
            author_name=args.author,
            author_email=args.email,
            repository=args.repo,
            scanner_kind=args.scanner_kind,
            bindings=args.bindings,
        )
    except ConfigError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    # Determine output directory
    if args.output is not None:
        output_dir = Path(args.output)
    else:
        output_dir = Path.cwd() / f"tree-sitter-{cfg.kebab_name.value}"

    try:
        emitted = emit_project(cfg, output_dir)
    except EmitError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    for f in emitted:
        print(f"  {f.relative_path}")

    # Validate
    if not args.no_validate:
        try:
            validate_project(cfg, output_dir)
            print(f"\nValidation passed. Project created at: {output_dir}")
        except ValidationError as e:
            print(f"\nWarning: {e}", file=sys.stderr)
            print(f"Project files written to: {output_dir}", file=sys.stderr)
            print("Fix the issue and run 'make generate' to retry.", file=sys.stderr)
            return 1
    else:
        print(f"\nProject created at: {output_dir} (validation skipped)")

    if cfg.bindings:
        print(
            f"\nTo generate binding boilerplate, run:\n"
            f"  cd {output_dir} && tree-sitter init --update"
        )

    return 0
