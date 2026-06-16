"""Tests for scripts/extract_changelog.py (loaded by file path, since
scripts/ is not an installed package)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "extract_changelog.py"
_spec = importlib.util.spec_from_file_location("extract_changelog", _SCRIPT)
assert _spec is not None and _spec.loader is not None
extract_changelog = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(extract_changelog)

SAMPLE = """\
# Changelog

## [Unreleased]

## [0.1.0] - 2026-06-15

### Added
- First release.
- Re2c scanner stub.

## [0.0.1] - 2026-01-01

### Added
- Nothing real.
"""


def test_extracts_named_version() -> None:
    body = extract_changelog.extract(SAMPLE, "0.1.0")
    assert "First release." in body
    assert "Re2c scanner stub." in body
    assert "Nothing real." not in body
    assert "Unreleased" not in body


def test_missing_version_raises() -> None:
    with pytest.raises(KeyError):
        extract_changelog.extract(SAMPLE, "9.9.9")


# Fixture where the target version is the LAST section, followed by
# trailing link-reference-definition lines (Keep a Changelog convention).
SAMPLE_WITH_LINK_REFS = """\
# Changelog

## [Unreleased]

## [0.1.0] - 2026-06-15

### Added
- First release.

[Unreleased]: https://github.com/example/repo/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/example/repo/releases/tag/v0.1.0
"""


def test_excludes_trailing_link_refs() -> None:
    """Body for the last version section must not include link-reference lines."""
    body = extract_changelog.extract(SAMPLE_WITH_LINK_REFS, "0.1.0")
    assert "First release." in body
    assert "[Unreleased]:" not in body
    assert "[0.1.0]:" not in body
    assert "releases/tag" not in body
