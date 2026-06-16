#!/usr/bin/env python3
"""Print the release-notes body for one version from CHANGELOG.md.

Reads a Keep a Changelog file and emits the lines under the
``## [VERSION] - DATE`` heading, up to (not including) the next ``## ``
heading. Exits non-zero if the version section is absent.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

# Matches a Keep a Changelog link-reference definition line, e.g.:
#   [Unreleased]: https://...
#   [0.1.0]: https://...
# These appear as a footer block after the last version section.
_LINK_REF_RE: re.Pattern[str] = re.compile(r"^\[[^\]]+\]:\s")


def extract(changelog: str, version: str) -> str:
    """Return the body under the heading for ``version``.

    Raises KeyError if no ``## [version]`` heading exists.
    """
    lines = changelog.splitlines()
    start: int | None = None
    for i, line in enumerate(lines):
        if line.startswith(f"## [{version}]"):
            start = i + 1
            break
    if start is None:
        raise KeyError(version)
    body: list[str] = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        if _LINK_REF_RE.match(line):
            break
        body.append(line)
    return "\n".join(body).strip() + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: extract_changelog.py VERSION", file=sys.stderr)
        return 2
    version = argv[1]
    path = Path(__file__).resolve().parent.parent / "CHANGELOG.md"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as e:
        print(f"cannot read {path}: {e}", file=sys.stderr)
        return 1
    try:
        sys.stdout.write(extract(text, version))
    except KeyError:
        print(f"no changelog section for version {version}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
