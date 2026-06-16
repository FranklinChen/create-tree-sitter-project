# create-tree-sitter-project

[![CI](https://github.com/FranklinChen/create-tree-sitter-project/actions/workflows/ci.yml/badge.svg)](https://github.com/FranklinChen/create-tree-sitter-project/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)](pyproject.toml)

Programmatically generate tree-sitter grammar project skeletons. No interactive prompts.

## Why?

`tree-sitter init` is interactive. In a fresh directory it prompts for grammar metadata and refuses to run without a real terminal (it exits with `Error: not a terminal` when stdin is not a TTY), so you cannot drive it by piping answers. It becomes non-interactive only once a `tree-sitter.json` already exists, and even then it scaffolds no external scanner, no Makefile, and runs no validation.

This tool fills that gap. In one non-interactive command it generates a correct `tree-sitter.json` (with derived, validated name variants) plus the parts `tree-sitter init` leaves out: a re2c external-scanner stub carrying the complete re2c-to-tree-sitter macro mapping, a Makefile, and a test layout. It then proves the result by running `re2c` and `tree-sitter generate`.

### Alternatives

If you do not need a re2c scanner, you may not need this tool:

- **Seed the config, then run `tree-sitter init`.** Write a minimal `tree-sitter.json` (a `grammars` array with `name`, `scope`, and `file-types`, plus optional `metadata` and `bindings`) and run `tree-sitter init`. With the config present, `init` runs non-interactively and emits `grammar.js`, `package.json`, the dotfiles, and binding boilerplate. It still will not create an external scanner, a Makefile, or validate anything.
- **Fake a terminal.** Drive the interactive prompts through a pseudo-terminal (`expect`, `script`, or Python's `pty`) to satisfy the TTY check.

This tool is most useful when you want a re2c-based external scanner, a Makefile, and a validated project from a single command, without hand-writing `tree-sitter.json` or knowing its schema.

## Install

Requires Python >= 3.11, [uv](https://docs.astral.sh/uv/), [re2c](https://re2c.org/), and [tree-sitter-cli](https://tree-sitter.github.io/).

```bash
# Install the CLI from the repository
uv tool install git+https://github.com/FranklinChen/create-tree-sitter-project

# Or install a wheel downloaded from the Releases page
uv tool install ./create_tree_sitter_project-0.1.0-py3-none-any.whl

# Or run from a local checkout without installing
uv run create-tree-sitter-project my_lang
```

## Usage

```bash
# Minimal: creates tree-sitter-my-lang/ with a re2c scanner stub
create-tree-sitter-project my_lang

# With options
create-tree-sitter-project my_lang \
  --description "My language grammar" \
  --file-types ml mli \
  --author "J. Doe" \
  --email "j@example.com" \
  --bindings c rust node

# Plain C scanner (no re2c)
create-tree-sitter-project my_lang --scanner

# No external scanner
create-tree-sitter-project my_lang --no-scanner

# Custom output directory
create-tree-sitter-project my_lang --output /tmp/my-project
```

After creation, the generated project is already validated (re2c compiled, parser generated). You can immediately:

```bash
cd tree-sitter-my-lang
tree-sitter parse <(echo "hello world")   # works immediately
make test                                  # runs test corpus
```

### CLI options

| Option | Default | Description |
|---|---|---|
| `NAME` (positional) | required | Grammar name (lowercase, underscores). Example: `my_lang` |
| `--scope SCOPE` | `source.{name}` | TextMate scope for editor integration |
| `--file-types EXT ...` | `[{name}]` | File extensions the grammar handles |
| `--description DESC` | `"A tree-sitter grammar"` | One-line description |
| `--version VER` | `0.1.0` | Semantic version |
| `--license SPDX` | `MIT` | License identifier |
| `--author NAME` | none | Author name |
| `--email EMAIL` | none | Author email |
| `--repo URL` | none | Repository URL |
| `--re2c-scanner` | **default** | Include a re2c external scanner |
| `--scanner` | | Include a plain C external scanner |
| `--no-scanner` | | No external scanner |
| `--bindings LANG ...` | none | Bindings to enable: `c`, `go`, `java`, `node`, `python`, `rust`, `swift`, `zig` |
| `--output DIR` | `tree-sitter-{name}` | Output directory |
| `--no-validate` | | Skip re2c + tree-sitter generate validation |

## What it generates

| File | Purpose |
|---|---|
| `tree-sitter.json` | Config (ABI 15, bindings flags, metadata) |
| `grammar.js` | Grammar stub with identifiers and optional externals |
| `Makefile` | Build: re2c + tree-sitter generate + test |
| `package.json` | npm metadata |
| `src/scanner.re` | Re2c scanner stub with complete macro mapping (if `--re2c-scanner`) |
| `src/scanner.c` | Plain C scanner stub (if `--scanner`) |
| `.gitignore`, `.gitattributes`, `.editorconfig` | VCS and editor config |
| `test/corpus/.gitkeep` | Test directory placeholder |

### Re2c scanner stub

The generated `src/scanner.re` includes the complete re2c-to-tree-sitter macro mapping:

```c
re2c:define:YYPEEK           = "lexer->lookahead";
re2c:define:YYSKIP           = "advance_recording(lexer, s);";
re2c:define:YYBACKUP         = "lexer->mark_end(lexer); s->backup_buf_len = s->buf_len;";
re2c:define:YYRESTORE        = "s->buf_len = s->backup_buf_len;";
re2c:define:YYGETCONDITION   = "s->cond";
re2c:define:YYSETCONDITION   = "s->cond = @@;";
```

It compiles and links immediately. Add your conditions and patterns.

## Generating language bindings

This tool writes `tree-sitter.json` with the binding flags you specify. To generate the actual binding boilerplate (C headers, Rust crate, Node addon, etc.):

```bash
cd tree-sitter-my-lang
tree-sitter init --update    # non-interactive when tree-sitter.json exists
```

## Development

```bash
uv sync
uvx pre-commit install
uv run ruff check . && uv run ruff format --check .   # lint + format
uv run mypy src/ tests/                                # strict type checking
uv run pytest -v                                       # unit + integration tests
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the full gate list and the I/O-boundary contract, and [examples/tree-sitter-re2c-demo](examples/tree-sitter-re2c-demo) for a sample of generated output.

## Architecture

```
src/create_tree_sitter_project/
  config.py       # ProjectConfig data model, newtypes, name derivation
  errors.py       # Domain error types (ConfigError, EmitError, ValidationError)
  emitter.py      # File writer (the only module with I/O)
  validate.py     # Post-generation validation (subprocess: re2c, tree-sitter)
  cli.py          # argparse CLI
  templates/
    core.py       # tree-sitter.json, grammar.js
    build.py      # Makefile, package.json
    git.py        # .gitignore, .gitattributes, .editorconfig
    scanner.py    # scanner.re (re2c) and scanner.c (plain C) stubs
```

All domain strings are newtypes (`GrammarName`, `KebabName`, `CamelName`, etc.). Config files are generated via `json.dumps` on typed dicts, not string concatenation. Templates are pure functions `(ProjectConfig) -> str` with no I/O.
