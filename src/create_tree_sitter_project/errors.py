"""Domain error types.

Each error carries structured information about what went wrong,
avoiding bare strings as error messages where possible.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class ConfigError(Exception):
    """Invalid project configuration (e.g., bad grammar name)."""

    field: str
    detail: str

    def __str__(self) -> str:
        return f"config error in '{self.field}': {self.detail}"


@dataclass(frozen=True)
class EmitError(Exception):
    """Failed to write a file to the output directory."""

    path: str
    detail: str

    def __str__(self) -> str:
        return f"emit error writing '{self.path}': {self.detail}"


@dataclass(frozen=True)
class ValidationError(Exception):
    """A post-generation validation step failed (re2c, tree-sitter generate, etc.)."""

    step: str
    returncode: int
    stderr: str

    def __str__(self) -> str:
        return (
            f"validation failed at '{self.step}'"
            f" (exit {self.returncode}): {self.stderr}"
        )
