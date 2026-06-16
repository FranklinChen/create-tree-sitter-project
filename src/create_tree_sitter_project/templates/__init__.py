"""Template functions that produce file contents from a ProjectConfig.

Each function takes a ProjectConfig and returns a string.
No file I/O; that's the emitter's job.
"""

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
from create_tree_sitter_project.templates.scanner import render_scanner_re

__all__ = [
    "render_grammar_js",
    "render_tree_sitter_json",
    "render_makefile",
    "render_package_json",
    "render_editorconfig",
    "render_gitattributes",
    "render_gitignore",
    "render_scanner_re",
]
