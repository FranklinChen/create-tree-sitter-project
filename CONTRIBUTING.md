# Contributing

Thanks for your interest in improving create-tree-sitter-project.

## Setup

Requires Python >= 3.11, [uv](https://docs.astral.sh/uv/),
[re2c](https://re2c.org/), and [tree-sitter-cli](https://tree-sitter.github.io/).

```bash
uv sync
uvx pre-commit install
```

## Quality gates

All of these run in CI and must pass before merge:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src/ tests/
uv run pytest -v --cov --cov-report=term-missing --cov-fail-under=85
```

## Architecture contract

The package keeps a strict I/O boundary; please preserve it:

- `templates/*` are pure functions `(ProjectConfig) -> str`. No file or
  subprocess access.
- `emitter.py` is the only module that writes to the filesystem.
- `validate.py` is the only module that spawns subprocesses.

If you change what the generator emits, regenerate the showcased example and
keep the drift test green:

```bash
./scripts/regenerate_example.sh
uv run pytest tests/test_example.py -v
```

## Releases

Releases are cut by pushing a `vX.Y.Z` tag after updating `CHANGELOG.md`. The
release workflow builds the sdist + wheel and attaches them to a GitHub Release
with notes taken from the matching changelog section.
