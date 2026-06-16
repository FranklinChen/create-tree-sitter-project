"""Core configuration templates: tree-sitter.json and grammar.js."""

from __future__ import annotations

import json
from typing import Any

from create_tree_sitter_project.config import ProjectConfig, ScannerKind


def render_tree_sitter_json(cfg: ProjectConfig) -> str:
    """Generate the tree-sitter.json configuration file.

    This is the file that controls ABI version, bindings, and metadata.
    With this file present, ``tree-sitter generate`` uses ABI 15 and
    ``tree-sitter init --update`` can generate binding boilerplate.
    """
    grammar: dict[str, Any] = {
        "name": cfg.name.value,
        "camelcase": cfg.camel_name.value,
        "scope": cfg.scope.value,
        "path": ".",
        "file-types": [ft.value for ft in cfg.file_types],
    }

    metadata: dict[str, Any] = {
        "version": cfg.version.value,
        "license": cfg.license.value,
        "description": cfg.description.value,
    }

    if cfg.author is not None:
        author_entry: dict[str, str] = {"name": cfg.author.name}
        if cfg.author.email:
            author_entry["email"] = cfg.author.email
        metadata["authors"] = [author_entry]

    if cfg.repository is not None:
        metadata["links"] = {"repository": cfg.repository.value}

    from create_tree_sitter_project.config import SUPPORTED_BINDINGS

    bindings = {lang: lang in cfg.bindings for lang in sorted(SUPPORTED_BINDINGS)}

    doc: dict[str, Any] = {
        "$schema": "https://tree-sitter.github.io/tree-sitter/assets/schemas/config.schema.json",
        "grammars": [grammar],
        "metadata": metadata,
        "bindings": bindings,
    }
    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"


def render_grammar_js(cfg: ProjectConfig) -> str:
    """Generate a minimal grammar.js stub.

    If the project uses an external scanner, the stub includes an
    ``externals`` declaration with a placeholder token.
    """
    name = cfg.name.value
    has_scanner = cfg.scanner_kind != ScannerKind.NONE

    externals_block = ""
    if has_scanner:
        externals_block = (
            "\n"
            "  // External tokens handled by the scanner (src/scanner.c).\n"
            "  // ORDER MATTERS: must match the TokenType enum in the scanner source.\n"
            "  externals: $ => [\n"
            "    $.todo_external_token,\n"
            "  ],\n"
        )

    return (
        f"/// @file Grammar for tree-sitter-{cfg.kebab_name.value}.\n"
        f"///\n"
        f"/// {cfg.description.value}\n"
        f"\n"
        f"module.exports = grammar({{\n"
        f'  name: "{name}",\n'
        f"{externals_block}"
        f"\n"
        f"  extras: $ => [/\\s/],\n"
        f"\n"
        f"  rules: {{\n"
        f"    // TODO: Replace with your grammar rules.\n"
        f"    source_file: $ => repeat($.identifier),\n"
        f"\n"
        f"    identifier: $ => /[a-zA-Z_]\\w*/,\n"
        f"  }},\n"
        f"}});\n"
    )
