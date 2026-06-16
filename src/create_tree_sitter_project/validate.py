"""Post-generation validation: run re2c and tree-sitter generate to verify the skeleton.

Each step is a subprocess call.  If any step fails, a ValidationError is raised
with the step name, exit code, and stderr.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from create_tree_sitter_project.config import ProjectConfig, ScannerKind
from create_tree_sitter_project.errors import ValidationError


def _run(step_name: str, cmd: list[str], cwd: Path) -> None:
    """Run a command and raise ValidationError on failure."""
    result = subprocess.run(
        cmd,
        cwd=cwd,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise ValidationError(
            step=step_name,
            returncode=result.returncode,
            stderr=result.stderr.strip(),
        )


def validate_project(cfg: ProjectConfig, project_dir: Path) -> None:
    """Run re2c (if applicable) and tree-sitter generate to verify the skeleton.

    Raises ValidationError if any step fails.
    """
    if cfg.scanner_kind == ScannerKind.RE2C:
        _run(
            step_name="re2c",
            cmd=[
                "re2c",
                "-c",
                "-W",
                "--no-generation-date",
                "-o",
                "src/scanner.c",
                "src/scanner.re",
            ],
            cwd=project_dir,
        )

    _run(
        step_name="tree-sitter generate",
        cmd=["tree-sitter", "generate"],
        cwd=project_dir,
    )
