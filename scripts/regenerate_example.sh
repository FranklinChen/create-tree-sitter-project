#!/usr/bin/env bash
# Regenerate the committed example skeleton from the current generator.
# Emits only the skeleton (no validation), so no generated parser.c appears.
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="$repo_root/examples/tree-sitter-re2c-demo"

rm -rf "$out"
uv run create-tree-sitter-project re2c_demo --no-validate --output "$out"
echo "Regenerated $out"
