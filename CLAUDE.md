# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Build and Install

Requires Python >= 3.11, [uv](https://docs.astral.sh/uv/), [re2c](https://re2c.org/), and [tree-sitter-cli](https://tree-sitter.github.io/). The package itself has zero runtime dependencies; `re2c` and `tree-sitter` are needed only at generation/validation time, not to import the library.

```bash
uv sync
```

## Test

```bash
uv run pytest -v                                  # full suite (54 tests)
uv run pytest tests/test_config.py -v             # one module
uv run pytest tests/test_config.py::TestGrammarName::test_valid_simple -v  # one test by node id (Class::method)
uv run pytest -k "scanner" -v                     # tests matching an expression
```

The suite splits by scope: `test_config.py` (data model, 26 tests), `test_templates.py` (template output, 22 tests), `test_integration.py` (end-to-end, 6 tests).

Integration tests (`tests/test_integration.py`) require `re2c` and `tree-sitter` on PATH. They create temporary directories, emit full projects, run re2c + tree-sitter generate, and verify the output parses. They are skipped automatically (via `pytest.mark.skipif`) if the tools are not installed, so a green local run with the tools absent does NOT mean the integration tests passed; CI installs both tools so it always exercises them.

## Lint and Type Check

```bash
uv run ruff check .            # lint
uv run ruff format --check .   # formatting
uv run mypy src/ tests/        # strict typing
```

CI also enforces branch coverage (`--cov-fail-under=85`) and runs the full
`{ubuntu, macos} x {3.11, 3.12, 3.13, 3.14}` matrix.

## Run

```bash
uv run create-tree-sitter-project my_lang
uv run create-tree-sitter-project my_lang --output /tmp/test --no-scanner
```

## Architecture

**Why this tool exists:** `tree-sitter init` is interactive. In a fresh directory it prompts for grammar metadata and refuses to run without a TTY (it errors `not a terminal` on non-TTY stdin); it becomes non-interactive only once a `tree-sitter.json` exists, and even then it scaffolds no external scanner, no Makefile, and runs no validation. This tool generates a validated `tree-sitter.json` plus the parts init omits (a re2c scanner stub with the full macro mapping, a Makefile, a test layout), then proves the result by running `re2c` and `tree-sitter generate`. A hand-written `tree-sitter.json` fed to `tree-sitter init` is a valid lighter-weight alternative when you do not need the re2c scanner.

**Pipeline:** CLI args → `ProjectConfig` (validated data model) → templates (pure functions) → emitter (file I/O) → validator (subprocess: re2c, tree-sitter generate)

**The I/O boundary is the spine of the design.** Keep it intact when editing:
- `templates/*` are pure `(ProjectConfig) -> str` functions. No file or subprocess access. This is what makes them unit-testable without temp dirs.
- `emitter.py` is the *only* module that writes to the filesystem.
- `validate.py` is the *only* module that spawns subprocesses.
A change that makes a template read a file, or the emitter shell out, breaks this contract.

**The crown jewel is `templates/scanner.py`.** The re2c stub embeds the complete mapping from re2c's generic API to tree-sitter's `TSLexer` (`YYPEEK`→`lexer->lookahead`, `YYBACKUP`/`YYRESTORE` → `mark_end` + save/restore buffer position, `YYGETCONDITION`/`YYSETCONDITION` → start-condition state). Getting this mapping right is the entire reason the project exists; it is what lets the generated `scanner.re` compile, link, and run immediately. Treat edits there as load-bearing, not cosmetic.

**Validation-failure behavior (non-obvious):** when `tree-sitter generate` or `re2c` fails, `main()` prints a warning, returns exit code 1, but the emitted files are *still left on disk* (the emit step already completed). The user is told to fix the issue and re-run `make generate`. `--no-validate` skips the subprocess step entirely (useful when `re2c`/`tree-sitter` are absent).

- **config.py**: `ProjectConfig` frozen dataclass with newtyped fields (`GrammarName`, `KebabName`, `CamelName`, `UpperName`, `Scope`, `Version`, `FileType`, etc.). Name variants derived at construction. `ProjectConfig.create()` is the only public constructor; it validates all inputs.
- **errors.py**: Three domain error types: `ConfigError` (invalid config field), `EmitError` (file write failure), `ValidationError` (subprocess failure with step name, exit code, stderr).
- **emitter.py**: The only module that performs file I/O. `emit_project(cfg, output_dir)` writes all skeleton files and returns a list of `EmittedFile` records.
- **validate.py**: Runs `re2c -c` and `tree-sitter generate` as subprocesses. Raises `ValidationError` on failure.
- **cli.py**: argparse CLI. `main(argv)` returns an int exit code (0 success, 1 error). All errors are caught and printed; no uncaught exceptions.
- **templates/**: Pure functions `(ProjectConfig) → str`. Each module handles one category:
  - `core.py`: `tree-sitter.json` (via `json.dumps` on typed dict), `grammar.js`
  - `build.py`: `Makefile`, `package.json` (via `json.dumps`)
  - `git.py`: `.gitignore`, `.gitattributes`, `.editorconfig` (static content)
  - `scanner.py`: `scanner.re` (re2c stub with macro mapping) and `scanner.c` (plain C stub)

## Development Guidelines

### Python conventions

- **Newtypes for all domain strings.** `GrammarName`, `KebabName`, `CamelName`, `UpperName`, `Scope`, `Version`, `License`, `FileType`, `Description`, `Repository`, `Author` are all frozen dataclasses wrapping primitives. No bare `str` for domain concepts.
- **`@dataclass(frozen=True)`** for all value types. Immutability by default.
- **`match` statements** over `if`/`elif` chains for `ScannerKind` dispatch. Exhaustive pattern matching.
- **`json.dumps` on typed dicts** for JSON output. Never concatenate JSON by hand.
- **Domain error types** (`ConfigError`, `EmitError`, `ValidationError`) over bare `Exception` or `ValueError`. Each carries structured fields, not just a message string.
- **No `Optional`**: use `X | None` syntax (PEP 604).
- **Zero runtime dependencies.** Only stdlib. Dev dependencies: pytest, pytest-cov, mypy, ruff.

### Testing

- **Test modules** organized by scope: `test_config.py` (data model), `test_templates.py` (template output), `test_integration.py` (end-to-end with real tools), `test_example.py` (asserts the committed `examples/` skeleton matches fresh emitter output), `test_extract_changelog.py` (the release-notes extractor script).
- **Integration tests use `pytest.mark.skipif`** when `re2c` or `tree-sitter` are not on PATH.
- **Test both success and error paths.** `ConfigError` for invalid names, versions, bindings.
- **`tmp_path` fixture** for integration tests: each test gets a fresh temporary directory.

### CI

- Always use the most recent major version of GitHub Actions. Before writing or editing workflows, check with `gh api repos/{owner}/{action}/releases/latest --jq '.tag_name'`.
- CI runs a matrix of `{ubuntu-latest, macos-latest}` x Python `{3.11, 3.12, 3.13, 3.14}`.
- Gates run cheapest-first: ruff (lint + format), then mypy, then pytest with branch coverage (`--cov-fail-under=85`).
- A separate `release.yml` builds the sdist + wheel and creates a GitHub Release on a `v*` tag push, with notes from the matching `CHANGELOG.md` section.
