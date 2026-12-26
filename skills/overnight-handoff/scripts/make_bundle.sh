#!/usr/bin/env bash
# Cria o bundle de uma tarefa a partir de um repositório local.
# uso: make_bundle.sh <repo> <saida> [ref]
set -euo pipefail

repo="${1:?uso: make_bundle.sh <repo> <saida> [ref]}"
out="${2:?uso: make_bundle.sh <repo> <saida> [ref]}"
ref="${3:-HEAD}"

mkdir -p "$out"
sha=$(git -C "$repo" rev-parse --verify "$ref^{commit}")
branch=$(git -C "$repo" rev-parse --abbrev-ref "$ref")
# use the full ref name so the bundle carries refs/heads/<branch>, not a bare HEAD
full=$(git -C "$repo" rev-parse --symbolic-full-name "$ref" 2>/dev/null || true)
case "$full" in refs/*) ;; *) full=$(git -C "$repo" symbolic-ref -q HEAD || echo "$sha");; esac

git -C "$repo" bundle create "$out/changes.bundle" "$full" >/dev/null

python3 - "$sha" "$branch" "$out/base.json" <<'PY'
import json, sys
sha, branch, path = sys.argv[1], sys.argv[2], sys.argv[3]
with open(path, "w", encoding="utf-8") as f:
    json.dump({"base": sha, "branch": branch, "bundle": "changes.bundle"}, f, indent=2)
PY

echo "bundle: $out/changes.bundle"
echo "base:   $sha"
