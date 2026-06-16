"""Git and editor configuration templates.

These are static (no name substitution needed), identical across projects.
"""

from create_tree_sitter_project.config import ProjectConfig


def render_gitignore(_cfg: ProjectConfig) -> str:
    """Generate a .gitignore for tree-sitter projects."""
    return """\
# Rust artifacts
target/

# Node artifacts
build/
prebuilds/
node_modules/

# Swift artifacts
.build/

# Go artifacts
_obj/

# Python artifacts
.venv/
dist/
*.egg-info
*.whl

# C artifacts
*.a
*.so
*.so.*
*.dylib
*.dll
*.pc
*.exp
*.lib

# Zig artifacts
.zig-cache/
zig-cache/
zig-out/

# Example dirs
/examples/*/

# Grammar volatiles
*.wasm
*.obj
*.o

# Archives
*.tar.gz
*.tgz
*.zip
*.jar
"""


def render_gitattributes(_cfg: ProjectConfig) -> str:
    """Generate a .gitattributes marking generated files for GitHub."""
    return """\
* text=auto eol=lf

# Generated source files
src/*.json linguist-generated
src/parser.c linguist-generated
src/tree_sitter/* linguist-generated
"""


def render_editorconfig(_cfg: ProjectConfig) -> str:
    """Generate an .editorconfig for consistent formatting."""
    return """\
root = true

[*]
charset = utf-8

[*.{json,toml,yml,gyp,xml}]
indent_style = space
indent_size = 2

[*.{js,ts}]
indent_style = space
indent_size = 2

[*.scm]
indent_style = space
indent_size = 2

[*.{c,cc,h}]
indent_style = space
indent_size = 4

[*.rs]
indent_style = space
indent_size = 4

[*.{py,pyi}]
indent_style = space
indent_size = 4

[Makefile]
indent_style = tab
indent_size = 8

[parser.c]
indent_size = 2

[{alloc,array,parser}.h]
indent_size = 2
"""
