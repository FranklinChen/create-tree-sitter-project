"""Build system templates: Makefile and package.json."""

from __future__ import annotations

import json
from typing import Any

from create_tree_sitter_project.config import ProjectConfig, ScannerKind


def render_makefile(cfg: ProjectConfig) -> str:
    """Generate a Makefile that chains re2c (if applicable) and tree-sitter generate."""
    kebab = cfg.kebab_name.value
    use_re2c = cfg.scanner_kind == ScannerKind.RE2C

    re2c_rule = ""
    re2c_dep = ""
    re2c_clean = ""
    if use_re2c:
        re2c_dep = " src/scanner.c"
        re2c_rule = (
            "\n"
            "# re2c generates the external scanner DFA from declarative patterns.\n"
            "# -c enables conditions (start states).\n"
            "src/scanner.c: src/scanner.re\n"
            "\tre2c -c -W --no-generation-date -o $@ $<\n"
        )
        re2c_clean = " src/scanner.c"

    return (
        f"LANGUAGE_NAME := tree-sitter-{kebab}\n"
        f"\n"
        f".PHONY: all generate test clean\n"
        f"\n"
        f"all: generate\n"
        f"\n"
        f"# Generate parser (and scanner if applicable)\n"
        f"generate:{re2c_dep}\n"
        f"\ttree-sitter generate\n"
        f"{re2c_rule}"
        f"\n"
        f"test: generate\n"
        f"\ttree-sitter test\n"
        f"\n"
        f"clean:\n"
        f"\trm -f src/parser.c{re2c_clean}\n"
    )


def render_package_json(cfg: ProjectConfig) -> str:
    """Generate a package.json with tree-sitter metadata."""
    kebab = cfg.kebab_name.value
    name = cfg.name.value

    doc: dict[str, Any] = {
        "name": f"tree-sitter-{kebab}",
        "version": cfg.version.value,
        "description": cfg.description.value,
        "main": "bindings/node",
        "types": "bindings/node",
        "keywords": ["tree-sitter", "parser", name],
        "tree-sitter": [
            {
                "scope": cfg.scope.value,
                "file-types": [ft.value for ft in cfg.file_types],
            }
        ],
        "license": cfg.license.value,
        "dependencies": {
            "node-addon-api": "^8.5.0",
            "node-gyp-build": "^4.8.4",
        },
        "devDependencies": {
            "tree-sitter-cli": "^0.26.7",
        },
    }

    if cfg.author is not None:
        if cfg.author.email:
            doc["author"] = f"{cfg.author.name} <{cfg.author.email}>"
        else:
            doc["author"] = cfg.author.name

    if cfg.repository is not None:
        doc["repository"] = {
            "type": "git",
            "url": cfg.repository.value,
        }

    return json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
