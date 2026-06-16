"""Tests for the ProjectConfig data model and name derivation."""

import pytest

from create_tree_sitter_project.config import (
    CamelName,
    GrammarName,
    KebabName,
    ProjectConfig,
    ScannerKind,
    UpperName,
)
from create_tree_sitter_project.errors import ConfigError

# ── GrammarName validation ───────────────────────────────────────


class TestGrammarName:
    def test_valid_simple(self) -> None:
        name = GrammarName(value="python")
        assert name.value == "python"

    def test_valid_with_underscores(self) -> None:
        name = GrammarName(value="re2c_demo")
        assert name.value == "re2c_demo"

    def test_valid_with_digits(self) -> None:
        name = GrammarName(value="c99")
        assert name.value == "c99"

    def test_rejects_uppercase(self) -> None:
        with pytest.raises(ConfigError, match="name"):
            GrammarName(value="Python")

    def test_rejects_hyphens(self) -> None:
        with pytest.raises(ConfigError, match="name"):
            GrammarName(value="my-lang")

    def test_rejects_leading_digit(self) -> None:
        with pytest.raises(ConfigError, match="name"):
            GrammarName(value="2fast")

    def test_rejects_empty(self) -> None:
        with pytest.raises(ConfigError, match="name"):
            GrammarName(value="")

    def test_rejects_leading_underscore(self) -> None:
        with pytest.raises(ConfigError, match="name"):
            GrammarName(value="_private")


# ── Name derivation ─────────────────────────────────────────────


class TestNameDerivation:
    """Test that ProjectConfig.create derives all name variants correctly."""

    def test_simple_name(self) -> None:
        cfg = ProjectConfig.create("python")
        assert cfg.name == GrammarName(value="python")
        assert cfg.kebab_name == KebabName(value="python")
        assert cfg.camel_name == CamelName(value="Python")
        assert cfg.upper_name == UpperName(value="PYTHON")

    def test_underscore_name(self) -> None:
        cfg = ProjectConfig.create("re2c_demo")
        assert cfg.kebab_name == KebabName(value="re2c-demo")
        assert cfg.camel_name == CamelName(value="Re2cDemo")
        assert cfg.upper_name == UpperName(value="RE2C_DEMO")

    def test_multi_segment_name(self) -> None:
        cfg = ProjectConfig.create("my_cool_lang")
        assert cfg.kebab_name == KebabName(value="my-cool-lang")
        assert cfg.camel_name == CamelName(value="MyCoolLang")
        assert cfg.upper_name == UpperName(value="MY_COOL_LANG")

    def test_single_char_name(self) -> None:
        cfg = ProjectConfig.create("c")
        assert cfg.kebab_name == KebabName(value="c")
        assert cfg.camel_name == CamelName(value="C")
        assert cfg.upper_name == UpperName(value="C")


# ── Default values ───────────────────────────────────────────────


class TestDefaults:
    def test_default_scope(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert cfg.scope.value == "source.my_lang"

    def test_custom_scope(self) -> None:
        cfg = ProjectConfig.create("my_lang", scope="source.custom")
        assert cfg.scope.value == "source.custom"

    def test_default_file_types(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert len(cfg.file_types) == 1
        assert cfg.file_types[0].value == "my_lang"

    def test_custom_file_types(self) -> None:
        cfg = ProjectConfig.create("my_lang", file_types=["ml", "mli"])
        assert len(cfg.file_types) == 2
        assert cfg.file_types[0].value == "ml"
        assert cfg.file_types[1].value == "mli"

    def test_default_version(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert cfg.version.value == "0.1.0"

    def test_default_scanner_kind(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert cfg.scanner_kind == ScannerKind.RE2C

    def test_default_bindings_empty(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert cfg.bindings == frozenset()

    def test_no_author_by_default(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert cfg.author is None

    def test_no_repository_by_default(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        assert cfg.repository is None


# ── Validation ───────────────────────────────────────────────────


class TestValidation:
    def test_invalid_version(self) -> None:
        with pytest.raises(ConfigError, match="version"):
            ProjectConfig.create("my_lang", version="1.0")

    def test_unknown_binding(self) -> None:
        with pytest.raises(ConfigError, match="bindings"):
            ProjectConfig.create("my_lang", bindings=["c", "haskell"])

    def test_valid_bindings(self) -> None:
        cfg = ProjectConfig.create("my_lang", bindings=["c", "rust", "node"])
        assert cfg.bindings == frozenset({"c", "rust", "node"})

    def test_author_with_name_only(self) -> None:
        cfg = ProjectConfig.create("my_lang", author_name="J. Doe")
        assert cfg.author is not None
        assert cfg.author.name == "J. Doe"
        assert cfg.author.email == ""

    def test_author_with_email(self) -> None:
        cfg = ProjectConfig.create(
            "my_lang", author_name="J. Doe", author_email="j@example.com"
        )
        assert cfg.author is not None
        assert cfg.author.email == "j@example.com"
