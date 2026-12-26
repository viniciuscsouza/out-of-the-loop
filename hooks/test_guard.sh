#!/usr/bin/env bash
# Testa o guard.py: bloqueia o caso negativo e libera o caso limpo.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp "$here/.agent-guard.example.json" "$tmp/.agent-guard.json"

run() { # run <payload> ; espera exit 2
  printf '%s' "$1" | python3 "$here/guard.py"
}
bad='{"tool_name":"write_file","tool_input":{"path":"src/App.tsx","content":"import { useEffect } from \"react\";"},"cwd":"'"$tmp"'"}'
good='{"tool_name":"write_file","tool_input":{"path":"src/App.tsx","content":"export function App(){ return null; }"},"cwd":"'"$tmp"'"}'

set +e
printf '%s' "$bad" | python3 "$here/guard.py" >/dev/null; a=$?
printf '%s' "$good" | python3 "$here/guard.py" >/dev/null; b=$?
set -e
[ "$a" -eq 2 ] || { echo "FALHOU: caso negativo devolveu $a"; exit 1; }
[ "$b" -eq 0 ] || { echo "FALHOU: caso limpo devolveu $b"; exit 1; }

# patch mode
badp='{"tool_name":"patch","tool_input":{"path":"a.ts","new_string":"// comentario"},"cwd":"'"$tmp"'"}'
set +e; printf '%s' "$badp" | python3 "$here/guard.py" >/dev/null; c=$?; set -e
[ "$c" -eq 2 ] || { echo "FALHOU: patch devolveu $c"; exit 1; }

echo "ok: negativo bloqueia (2), limpo passa (0), patch bloqueia (2)"
