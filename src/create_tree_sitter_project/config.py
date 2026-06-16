"""Project configuration: the typed data model for a tree-sitter skeleton.

Every string that carries domain meaning is a newtype (a frozen dataclass
wrapping a str).  Name variants (kebab-case, CamelCase, UPPER_SNAKE) are
derived at construction time and validated, not computed on the fly from
bare strings.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum, unique

from create_tree_sitter_project.errors import ConfigError

# ── Name newtypes ────────────────────────────────────────────────

# Invariant: lowercase ASCII + underscores, starts with a letter.
_GRAMMAR_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")


@dataclass(frozen=True)
class GrammarName:
    """The grammar name as it appears in grammar.js and C function symbols.

    Invariant: lowercase ASCII letters, digits, and underscores only.
    Must start with a letter.  Example: ``re2c_demo``.
    """

    value: str

    def __post_init__(self) -> None:
        if not _GRAMMAR_NAME_RE.match(self.value):
            raise ConfigError(
                field="name",
                detail=(
                    f"'{self.value}' is not a valid grammar name "
                    "(must match [a-z][a-z0-9_]*)"
                ),
            )


@dataclass(frozen=True)
class KebabName:
    """Kebab-case form used in package names and file paths.

    Derived from GrammarName by replacing underscores with hyphens.
    Example: ``re2c-demo``.
    """

    value: str


@dataclass(frozen=True)
class CamelName:
    """CamelCase form used in Swift/Java bindings and Rust docs.

    Derived from GrammarName by capitalizing each underscore-separated
    segment.  Example: ``Re2cDemo``.
    """

    value: str


@dataclass(frozen=True)
class UpperName:
    """UPPER_SNAKE_CASE form used in C header guards.

    Derived from GrammarName by uppercasing.
    Example: ``RE2C_DEMO``.
    """

    value: str


@dataclass(frozen=True)
class Scope:
    """TextMate scope for editor integration.

    Example: ``source.re2c_demo``.
    """

    value: str


@dataclass(frozen=True)
class Description:
    """One-line project description."""

    value: str


@dataclass(frozen=True)
class Version:
    """Semantic version string.

    Invariant: must match MAJOR.MINOR.PATCH.
    """

    value: str

    def __post_init__(self) -> None:
        if not re.match(r"^\d+\.\d+\.\d+$", self.value):
            raise ConfigError(
                field="version",
                detail=(
                    f"'{self.value}' is not a valid semver (expected MAJOR.MINOR.PATCH)"
                ),
            )


@dataclass(frozen=True)
class License:
    """SPDX license identifier."""

    value: str


@dataclass(frozen=True)
class Author:
    """Author name and email."""

    name: str
    email: str


@dataclass(frozen=True)
class Repository:
    """Git repository URL."""

    value: str


@dataclass(frozen=True)
class FileType:
    """A file extension (without leading dot) that the grammar handles."""

    value: str


# ── Enums ────────────────────────────────────────────────────────


@unique
class ScannerKind(Enum):
    """Whether and how the grammar uses an external scanner."""

    NONE = "none"
    PLAIN_C = "c"
    RE2C = "re2c"


# All binding languages that tree-sitter init --update can generate.
SUPPORTED_BINDINGS = frozenset(
    {"c", "go", "java", "node", "python", "rust", "swift", "zig"}
)


# ── Name derivation ─────────────────────────────────────────────


def _to_kebab(name: GrammarName) -> KebabName:
    """``re2c_demo`` → ``re2c-demo``."""
    return KebabName(value=name.value.replace("_", "-"))


def _to_camel(name: GrammarName) -> CamelName:
    """``re2c_demo`` → ``Re2cDemo``."""
    parts = name.value.split("_")
    return CamelName(value="".join(part.capitalize() for part in parts))


def _to_upper(name: GrammarName) -> UpperName:
    """``re2c_demo`` → ``RE2C_DEMO``."""
    return UpperName(value=name.value.upper())


def _default_scope(name: GrammarName) -> Scope:
    """``re2c_demo`` → ``source.re2c_demo``."""
    return Scope(value=f"source.{name.value}")


# ── ProjectConfig ────────────────────────────────────────────────


@dataclass(frozen=True)
class ProjectConfig:
    """Complete, validated configuration for a tree-sitter project skeleton.

    All name variants are pre-computed at construction time.
    Every field is typed: no bare strings for domain concepts.
    """

    # Core identity
    name: GrammarName
    kebab_name: KebabName
    camel_name: CamelName
    upper_name: UpperName

    # Metadata
    scope: Scope
    file_types: tuple[FileType, ...]
    description: Description
    version: Version
    license: License

    # Optional metadata
    author: Author | None
    repository: Repository | None

    # Scanner
    scanner_kind: ScannerKind

    # Bindings (validated subset of SUPPORTED_BINDINGS)
    bindings: frozenset[str]

    @staticmethod
    def create(
        name: str,
        *,
        scope: str | None = None,
        file_types: list[str] | None = None,
        description: str = "A tree-sitter grammar",
        version: str = "0.1.0",
        license: str = "MIT",
        author_name: str | None = None,
        author_email: str | None = None,
        repository: str | None = None,
        scanner_kind: ScannerKind = ScannerKind.RE2C,
        bindings: list[str] | None = None,
    ) -> ProjectConfig:
        """Construct a ProjectConfig from raw strings, validating everything.

        This is the only public constructor.  It validates the grammar name,
        derives all name variants, and checks that bindings are recognized.
        """
        grammar_name = GrammarName(value=name)
        kebab = _to_kebab(grammar_name)

        resolved_scope = (
            Scope(value=scope) if scope is not None else _default_scope(grammar_name)
        )

        resolved_file_types = (
            tuple(FileType(value=ft) for ft in file_types)
            if file_types is not None
            else (FileType(value=grammar_name.value),)
        )

        author = (
            Author(name=author_name, email=author_email or "")
            if author_name is not None
            else None
        )

        repo = Repository(value=repository) if repository is not None else None

        resolved_bindings = frozenset(bindings) if bindings is not None else frozenset()
        unknown = resolved_bindings - SUPPORTED_BINDINGS
        if unknown:
            raise ConfigError(
                field="bindings",
                detail=f"unknown binding(s): {', '.join(sorted(unknown))}",
            )

        return ProjectConfig(
            name=grammar_name,
            kebab_name=kebab,
            camel_name=_to_camel(grammar_name),
            upper_name=_to_upper(grammar_name),
            scope=resolved_scope,
            file_types=resolved_file_types,
            description=Description(value=description),
            version=Version(value=version),
            license=License(value=license),
            author=author,
            repository=repo,
            scanner_kind=scanner_kind,
            bindings=resolved_bindings,
        )
