"""Tests for template rendering functions."""

import json

from create_tree_sitter_project.config import ProjectConfig, ScannerKind
from create_tree_sitter_project.templates.build import (
    render_makefile,
    render_package_json,
)
from create_tree_sitter_project.templates.core import (
    render_grammar_js,
    render_tree_sitter_json,
)
from create_tree_sitter_project.templates.scanner import (
    render_scanner_c,
    render_scanner_re,
)


class TestTreeSitterJson:
    def test_valid_json(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_tree_sitter_json(cfg)
        doc = json.loads(content)
        assert doc["grammars"][0]["name"] == "my_lang"

    def test_camelcase_in_grammar(self) -> None:
        cfg = ProjectConfig.create("my_cool_lang")
        doc = json.loads(render_tree_sitter_json(cfg))
        assert doc["grammars"][0]["camelcase"] == "MyCoolLang"

    def test_scope(self) -> None:
        cfg = ProjectConfig.create("my_lang", scope="source.custom")
        doc = json.loads(render_tree_sitter_json(cfg))
        assert doc["grammars"][0]["scope"] == "source.custom"

    def test_file_types(self) -> None:
        cfg = ProjectConfig.create("my_lang", file_types=["ml", "mli"])
        doc = json.loads(render_tree_sitter_json(cfg))
        assert doc["grammars"][0]["file-types"] == ["ml", "mli"]

    def test_bindings_flags(self) -> None:
        cfg = ProjectConfig.create("my_lang", bindings=["c", "rust"])
        doc = json.loads(render_tree_sitter_json(cfg))
        assert doc["bindings"]["c"] is True
        assert doc["bindings"]["rust"] is True
        assert doc["bindings"]["python"] is False

    def test_no_bindings(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        doc = json.loads(render_tree_sitter_json(cfg))
        assert all(v is False for v in doc["bindings"].values())

    def test_metadata(self) -> None:
        cfg = ProjectConfig.create(
            "my_lang",
            description="Test grammar",
            version="1.2.3",
            license="Apache-2.0",
        )
        doc = json.loads(render_tree_sitter_json(cfg))
        assert doc["metadata"]["description"] == "Test grammar"
        assert doc["metadata"]["version"] == "1.2.3"
        assert doc["metadata"]["license"] == "Apache-2.0"

    def test_author_included(self) -> None:
        cfg = ProjectConfig.create(
            "my_lang", author_name="J. Doe", author_email="j@x.com"
        )
        doc = json.loads(render_tree_sitter_json(cfg))
        assert doc["metadata"]["authors"][0]["name"] == "J. Doe"
        assert doc["metadata"]["authors"][0]["email"] == "j@x.com"

    def test_no_author(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        doc = json.loads(render_tree_sitter_json(cfg))
        assert "authors" not in doc["metadata"]


class TestGrammarJs:
    def test_contains_grammar_name(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_grammar_js(cfg)
        assert 'name: "my_lang"' in content

    def test_has_externals_with_scanner(self) -> None:
        cfg = ProjectConfig.create("my_lang", scanner_kind=ScannerKind.RE2C)
        content = render_grammar_js(cfg)
        assert "externals:" in content

    def test_no_externals_without_scanner(self) -> None:
        cfg = ProjectConfig.create("my_lang", scanner_kind=ScannerKind.NONE)
        content = render_grammar_js(cfg)
        assert "externals:" not in content


class TestMakefile:
    def test_has_re2c_step(self) -> None:
        cfg = ProjectConfig.create("my_lang", scanner_kind=ScannerKind.RE2C)
        content = render_makefile(cfg)
        assert "re2c -c" in content
        assert "src/scanner.c: src/scanner.re" in content

    def test_no_re2c_without_scanner(self) -> None:
        cfg = ProjectConfig.create("my_lang", scanner_kind=ScannerKind.NONE)
        content = render_makefile(cfg)
        assert "re2c" not in content

    def test_language_name(self) -> None:
        cfg = ProjectConfig.create("my_cool_lang")
        content = render_makefile(cfg)
        assert "tree-sitter-my-cool-lang" in content


class TestPackageJson:
    def test_valid_json(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        doc = json.loads(render_package_json(cfg))
        assert doc["name"] == "tree-sitter-my-lang"

    def test_version(self) -> None:
        cfg = ProjectConfig.create("my_lang", version="2.0.0")
        doc = json.loads(render_package_json(cfg))
        assert doc["version"] == "2.0.0"


class TestScannerRe:
    def test_contains_function_names(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_scanner_re(cfg)
        assert "tree_sitter_my_lang_external_scanner_create" in content
        assert "tree_sitter_my_lang_external_scanner_scan" in content

    def test_contains_re2c_block(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_scanner_re(cfg)
        assert "/*!re2c" in content
        assert "/*!conditions:re2c*/" in content

    def test_contains_macro_mapping(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_scanner_re(cfg)
        assert "YYPEEK" in content
        assert "YYSKIP" in content
        assert "YYBACKUP" in content
        assert "YYRESTORE" in content
        assert "YYGETCONDITION" in content
        assert "YYSETCONDITION" in content


class TestScannerC:
    def test_contains_function_names(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_scanner_c(cfg)
        assert "tree_sitter_my_lang_external_scanner_create" in content

    def test_no_re2c_block(self) -> None:
        cfg = ProjectConfig.create("my_lang")
        content = render_scanner_c(cfg)
        assert "/*!re2c" not in content
