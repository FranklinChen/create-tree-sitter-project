/// @file Grammar for tree-sitter-re2c-demo.
///
/// A tree-sitter grammar

module.exports = grammar({
  name: "re2c_demo",

  // External tokens handled by the scanner (src/scanner.c).
  // ORDER MATTERS: must match the TokenType enum in the scanner source.
  externals: $ => [
    $.todo_external_token,
  ],

  extras: $ => [/\s/],

  rules: {
    // TODO: Replace with your grammar rules.
    source_file: $ => repeat($.identifier),

    identifier: $ => /[a-zA-Z_]\w*/,
  },
});
