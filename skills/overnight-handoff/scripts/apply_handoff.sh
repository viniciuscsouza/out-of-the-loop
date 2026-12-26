#!/usr/bin/env bash
# Aplica um handoff noturno: busca o bundle e cria um worktree na base.
# uso: apply_handoff.sh <pasta-do-handoff> <repo-local>
set -euo pipefail

handoff="${1:?uso: apply_handoff.sh <pasta-do-handoff> <repo-local>}"
repo="${2:?uso: apply_handoff.sh <pasta-do-handoff> <repo-local>}"

bundle="$handoff/changes.bundle"
[ -f "$bundle" ] || { echo "sem $bundle" >&2; exit 1; }

meta=""
for f in "$handoff/manifest.json" "$handoff/base.json"; do
  [ -f "$f" ] && meta="$f" && break
done
[ -n "$meta" ] || { echo "sem manifest.json nem base.json em $handoff" >&2; exit 1; }

base=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("base",""))' "$meta")
branch=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1])).get("branch",""))' "$meta")
[ -n "$base" ] || { echo "manifesto sem campo base" >&2; exit 1; }

if ! git -C "$repo" cat-file -e "${base}^{commit}" 2>/dev/null; then
  echo "base $base não existe em $repo. Não aplique." >&2
  exit 2
fi

git -C "$repo" fetch "$bundle" '+refs/heads/*:refs/remotes/handoff/*' >/dev/null 2>&1 || {
  echo "falha ao buscar $bundle" >&2; exit 3; }

if [ -z "$branch" ]; then
  branch=$(git -C "$repo" for-each-ref --format='%(refname:short)' refs/remotes/handoff | head -n 1 | sed 's#^handoff/##')
fi
[ -n "$branch" ] || { echo "bundle sem branch" >&2; exit 3; }

name=$(basename "$branch" | tr '/' '-' | cut -c1-40)
wt="$repo/../handoff-$name"

if [ -d "$wt" ]; then
  echo "worktree já existe: $wt" >&2
else
  git -C "$repo" worktree add --detach "$wt" "handoff/$branch" >/dev/null
fi

echo "worktree: $wt"
echo "diff:     git -C $wt diff $base HEAD --stat"
echo "proximo:  rode os checks do manifest.json antes de qualquer merge"
