"""External scanner template: re2c or plain C stub.

The re2c stub includes the complete macro mapping from re2c's generic
API to tree-sitter's TSLexer, with a NORMAL condition placeholder
that compiles and links immediately.
"""

from create_tree_sitter_project.config import ProjectConfig


def render_scanner_re(cfg: ProjectConfig) -> str:
    """Generate a src/scanner.re stub with the re2c ↔ tree-sitter macro mapping.

    The stub compiles, links, and runs (returning false for everything).
    The user fills in patterns and conditions.
    """
    name = cfg.name.value
    return f"""\
/**
 * @file External scanner for tree-sitter-{cfg.kebab_name.value}.
 *
 * Re2c start states (conditions) drive the scanner.  The re2c generic
 * API is mapped to tree-sitter's TSLexer:
 *
 *   YYPEEK           -> lexer->lookahead  (Unicode code point)
 *   YYSKIP           -> advance_recording(lexer, s)
 *   YYBACKUP         -> mark_end + save buf position
 *   YYRESTORE        -> restore buf position (mark_end already set)
 *   YYGETCONDITION   -> s->cond
 *   YYSETCONDITION   -> s->cond = @@
 *
 * Build: re2c -c -W --no-generation-date -o src/scanner.c src/scanner.re
 */

#include "tree_sitter/parser.h"

#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

/* ── Token types (must match grammar.js externals array order) ─── */

enum TokenType {{
    TODO_EXTERNAL_TOKEN,
}};

/* ── re2c condition enum ─────────────────────────────────────── */

/*!conditions:re2c*/

/* ── Scanner state ───────────────────────────────────────────── */

typedef struct {{
    /* Current re2c condition. */
    int cond;

    /* Temporary buffer: advance_recording() stores each consumed
     * character here so action code can inspect what was matched. */
    char buf[128];
    unsigned buf_len;

    /* Saved buf_len for YYBACKUP/YYRESTORE. */
    unsigned backup_buf_len;
}} Scanner;

/* Record the current lookahead char into s->buf and advance.
 * This bridges re2c's YYSKIP to tree-sitter's lexer. */
static void advance_recording(TSLexer *lexer, Scanner *s) {{
    if (s->buf_len < sizeof(s->buf)) {{
        s->buf[s->buf_len++] = (char)lexer->lookahead;
    }}
    lexer->advance(lexer, false);
}}

/* ── Tree-sitter external scanner lifecycle ──────────────────── */

void *tree_sitter_{name}_external_scanner_create(void) {{
    return calloc(1, sizeof(Scanner));
}}

void tree_sitter_{name}_external_scanner_destroy(void *payload) {{
    free(payload);
}}

unsigned tree_sitter_{name}_external_scanner_serialize(
    void *payload, char *buffer
) {{
    Scanner *s = (Scanner *)payload;
    buffer[0] = (char)s->cond;
    return 1;
}}

void tree_sitter_{name}_external_scanner_deserialize(
    void *payload, const char *buffer, unsigned length
) {{
    Scanner *s = (Scanner *)payload;
    s->cond = (length > 0) ? (int)(unsigned char)buffer[0] : yycNORMAL;
}}

/* ── The scan function ───────────────────────────────────────── */

bool tree_sitter_{name}_external_scanner_scan(
    void *payload,
    TSLexer *lexer,
    const bool *valid_symbols
) {{
    Scanner *s = (Scanner *)payload;
    s->buf_len = 0;

    /*!re2c
        re2c:api = custom;
        re2c:api:style = free-form;
        re2c:define:YYCTYPE          = int;
        re2c:define:YYPEEK           = "lexer->lookahead";
        re2c:define:YYSKIP           = "advance_recording(lexer, s);";
        re2c:define:YYBACKUP         = "lexer->mark_end(lexer); s->backup_buf_len = s->buf_len;";
        re2c:define:YYRESTORE        = "s->buf_len = s->backup_buf_len;";
        re2c:define:YYLESSTHAN       = "lexer->eof(lexer)";
        re2c:define:YYGETCONDITION   = "s->cond";
        re2c:define:YYSETCONDITION   = "s->cond = @@;";
        re2c:yyfill:enable           = 0;
        re2c:eof                     = 0;

        // TODO: Add your conditions and patterns here.
        // Example:
        //   <NORMAL> "keyword" {{ lexer->mark_end(lexer); lexer->result_symbol = MY_TOKEN; return true; }}

        <NORMAL> * {{ return false; }}
        <NORMAL> $ {{ return false; }}
    */
}}
"""


def render_scanner_c(cfg: ProjectConfig) -> str:
    """Generate a plain C scanner stub (no re2c)."""
    name = cfg.name.value
    return f"""\
/**
 * @file External scanner for tree-sitter-{cfg.kebab_name.value}.
 */

#include "tree_sitter/parser.h"

#include <stdbool.h>
#include <stdlib.h>
#include <string.h>

/* ── Token types (must match grammar.js externals array order) ─── */

enum TokenType {{
    TODO_EXTERNAL_TOKEN,
}};

void *tree_sitter_{name}_external_scanner_create(void) {{
    return NULL;
}}

void tree_sitter_{name}_external_scanner_destroy(void *payload) {{
    (void)payload;
}}

unsigned tree_sitter_{name}_external_scanner_serialize(
    void *payload, char *buffer
) {{
    (void)payload;
    (void)buffer;
    return 0;
}}

void tree_sitter_{name}_external_scanner_deserialize(
    void *payload, const char *buffer, unsigned length
) {{
    (void)payload;
    (void)buffer;
    (void)length;
}}

bool tree_sitter_{name}_external_scanner_scan(
    void *payload,
    TSLexer *lexer,
    const bool *valid_symbols
) {{
    (void)payload;
    (void)lexer;
    (void)valid_symbols;
    /* TODO: Implement your scanner here. */
    return false;
}}
"""
