# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-06-15

### Added
- Non-interactive generation of tree-sitter grammar project skeletons.
- Optional external scanner: re2c stub (default), plain C stub, or none.
- Typed configuration model with newtyped name variants and domain errors.
- Post-generation validation that runs re2c and tree-sitter generate.
- Language binding flags for c, go, java, node, python, rust, swift, zig.
- Committed example skeleton (examples/tree-sitter-re2c-demo) with a drift test.
- CI matrix across Python 3.11-3.14 on Ubuntu and macOS with ruff, mypy,
  and coverage gates.

[Unreleased]: https://github.com/FranklinChen/create-tree-sitter-project/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/FranklinChen/create-tree-sitter-project/releases/tag/v0.1.0
