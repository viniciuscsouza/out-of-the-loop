#!/usr/bin/env python3
"""Guarda de padrões banidos para agentes.

Dois modos:

1. Hook `pre_tool_call` do Hermes (padrão): lê o JSON em stdin e responde em
   stdout. Bloqueia `write_file` e `patch` quando o texto viola uma regra de
   `.agent-guard.json` (na raiz do cwd ou apontada por $AGENT_GUARD_RULES).
   exit 2 = bloqueado.

2. Git: `guard.py --staged` (o pre-commit chama) ou `guard.py --files a.ts b.ts`.
   exit 1 = violação.

Regras (.agent-guard.json):
{
  "rules": [
    {"id": "use-effect", "pattern": "\\buseEffect\\b", "include": ["*.tsx", "*.ts"],
     "message": "useEffect e banido neste projeto."},
    {"id": "comment", "pattern": "^\\s*//", "include": ["*.ts", "*.tsx"],
     "unless": "https?://", "message": "Sem comentario narrativo."}
  ]
}
`pattern` roda por linha. `include` é glob no caminho (fnmatch). `unless` é uma
regex que neutraliza a regra naquela linha.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_FILE = ".agent-guard.json"


def load_rules(cwd: str) -> list[dict]:
    path = Path(os.environ.get("AGENT_GUARD_RULES", "")) if os.environ.get("AGENT_GUARD_RULES") else Path(cwd) / DEFAULT_FILE
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:  # regra quebrada: falha fechada (bloqueia)
        raise SystemExit(f"agent-guard: {path} invalido: {exc}")
    rules = data.get("rules", [])
    for r in rules:
        r["_re"] = re.compile(r["pattern"])
        r["_unless"] = re.compile(r["unless"]) if r.get("unless") else None
    return rules


def matches(path: str, rules: list[dict]) -> list[dict]:
    name = path.split("/")[-1]
    return [r for r in rules if any(fnmatch.fnmatch(name, g) or fnmatch.fnmatch(path, g) for g in r.get("include", ["*"]))]


def check_text(path: str, text: str, rules: list[dict]) -> list[str]:
    hits = []
    for line in text.splitlines():
        for r in matches(path, rules):
            if r["_unless"] and r["_unless"].search(line):
                continue
            if r["_re"].search(line):
                hits.append(f"[{r['id']}] {r.get('message', 'padrao banido')} ({path}: {line.strip()[:80]})")
    return hits


def hook_mode() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw or "{}")
    except Exception:
        return 0
    if payload.get("tool_name") not in ("write_file", "patch"):
        return 0
    inp = payload.get("tool_input") or {}
    path = inp.get("path") or ""
    text = inp.get("content") or inp.get("new_string") or ""
    if not text:
        return 0
    cwd = payload.get("cwd") or os.getcwd()
    try:
        rules = load_rules(cwd)
    except SystemExit as exc:
        print(json.dumps({"action": "block", "message": str(exc)}))
        return 2
    hits = check_text(path, text, rules)
    if hits:
        print(json.dumps({"action": "block", "message": "agent-guard: " + " | ".join(hits)}, ensure_ascii=False))
        return 2
    return 0


def git_staged() -> int:
    out = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"], capture_output=True, text=True)
    files = [f for f in out.stdout.splitlines() if f.strip()]
    hits: list[str] = []
    for f in files:
        show = subprocess.run(["git", "show", f":{f}"], capture_output=True, text=True)
        hits += check_text(f, show.stdout, load_rules(os.getcwd()))
    if hits:
        print("\n".join(hits), file=sys.stderr)
        return 1
    return 0


def git_files(paths: list[str]) -> int:
    rules = load_rules(os.getcwd())
    hits: list[str] = []
    for f in paths:
        p = Path(f)
        if p.is_file():
            hits += check_text(f, p.read_text(encoding="utf-8", errors="ignore"), rules)
    if hits:
        print("\n".join(hits), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--staged":
        sys.exit(git_staged())
    if len(sys.argv) > 1 and sys.argv[1] == "--files":
        sys.exit(git_files(sys.argv[2:]))
    sys.exit(hook_mode())
