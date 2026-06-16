"""The committed example under examples/ must match fresh emitter output.

This guards against the generator drifting away from its showcased skeleton.
It uses only the emitter (no re2c / tree-sitter), so it runs unconditionally.
"""

from __future__ import annotations

from pathlib import Path

from create_tree_sitter_project.config import ProjectConfig
from create_tree_sitter_project.emitter import emit_project

EXAMPLE_NAME = "re2c_demo"
EXAMPLE_DIR = (
    Path(__file__).resolve().parent.parent / "examples" / "tree-sitter-re2c-demo"
)


def _relative_files(root: Path) -> set[str]:
    """Every file under root as a POSIX-style relative path string."""
    return {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}


def test_example_matches_emitter(tmp_path: Path) -> None:
    cfg = ProjectConfig.create(name=EXAMPLE_NAME)
    emit_project(cfg, tmp_path)

    emitted = _relative_files(tmp_path)
    committed = _relative_files(EXAMPLE_DIR)
    assert emitted == committed, (
        f"file set differs: only emitted={emitted - committed}, "
        f"only committed={committed - emitted}"
    )

    for rel in sorted(emitted):
        assert (tmp_path / rel).read_bytes() == (EXAMPLE_DIR / rel).read_bytes(), (
            f"content differs for {rel}"
        )
