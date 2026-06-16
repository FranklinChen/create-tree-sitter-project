LANGUAGE_NAME := tree-sitter-re2c-demo

.PHONY: all generate test clean

all: generate

# Generate parser (and scanner if applicable)
generate: src/scanner.c
	tree-sitter generate

# re2c generates the external scanner DFA from declarative patterns.
# -c enables conditions (start states).
src/scanner.c: src/scanner.re
	re2c -c -W --no-generation-date -o $@ $<

test: generate
	tree-sitter test

clean:
	rm -f src/parser.c src/scanner.c
