#!/usr/bin/env python3
"""Onde o humano ainda entra no loop.

Lê o banco de sessões do Hermes (state.db, somente leitura) e mede, por sessão,
três sinais de trabalho manual:

- oferta de aprovação: resposta final do assistente que termina oferecendo a
  próxima ação ("quer que eu...?", "posso...?");
- correção: mensagem do usuário com "não", "errado", "refaz", "de novo";
- pergunta ao humano: chamada da ferramenta clarify.

Uso:
    python3 audit_sessions.py --db ~/.hermes/state.db --out audit/
    python3 audit_sessions.py --db state.db --top 20 --quiet

Saída: audit_summary.md e audit_sessions.tsv no diretório --out.
"""
from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

APPROVAL_RE = re.compile(
    r"(quer que eu|quer q(ue)? eu|posso |devo |prefere|confirma|quer que eu (faça|aja|seja))", re.I
)
CORRECTION_RE = re.compile(r"(\bnão\b|\bna verdade\b|\berrado\b|\brefaz\b|\bde novo\b|\bjá pedi\b)", re.I)

FINAL = "role = 'assistant' AND content IS NOT NULL AND content != '' AND (tool_calls IS NULL OR tool_calls = '')"


def connect(path: Path) -> sqlite3.Connection:
    if not path.exists():
        raise SystemExit(f"banco não encontrado: {path}")
    return sqlite3.connect(f"file:{path}?mode=ro", uri=True)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--db", default=str(Path.home() / ".hermes" / "state.db"), help="caminho do state.db")
    p.add_argument("--out", default="audit", help="diretório de saída")
    p.add_argument("--top", type=int, default=15, help="quantas sessões listar no resumo")
    p.add_argument("--quiet", action="store_true", help="não imprimir o resumo")
    args = p.parse_args()

    db = connect(Path(args.db).expanduser())
    cur = db.cursor()

    sessions = {
        row[0]: {"started_at": row[1], "title": row[2] or "", "model": row[3] or ""}
        for row in cur.execute("SELECT id, started_at, title, model FROM sessions")
    }

    rows = {}
    for sid, cats, content in cur.execute(
        f"""
        SELECT session_id, 'user', content FROM messages WHERE role = 'user'
        UNION ALL
        SELECT session_id, 'final', content FROM messages WHERE {FINAL}
        UNION ALL
        SELECT session_id, 'clarify', '' FROM messages WHERE tool_name = 'clarify'
        """
    ):
        r = rows.setdefault(sid, {"user": 0, "approval": 0, "correction": 0, "clarify": 0})
        if cats == "user":
            r["user"] += 1
            if CORRECTION_RE.search(content or ""):
                r["correction"] += 1
        elif cats == "final":
            if APPROVAL_RE.search(content or ""):
                r["approval"] += 1
        else:
            r["clarify"] += 1

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    def score(r):
        return r["approval"] * 2 + r["correction"] + r["clarify"] * 3

    ordered = sorted(
        ((sid, r, score(r)) for sid, r in rows.items()), key=lambda x: (-x[2], -x[1]["user"])
    )

    tsv = out / "audit_sessions.tsv"
    with tsv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["session_id", "date", "user_msgs", "approval_offers", "corrections", "clarify_calls", "score", "title"])
        for sid, r, sc in ordered:
            s = sessions.get(sid, {})
            date = ""
            if s.get("started_at"):
                from datetime import datetime, timezone

                date = datetime.fromtimestamp(s["started_at"], timezone.utc).date().isoformat()
            w.writerow([sid, date, r["user"], r["approval"], r["correction"], r["clarify"], sc, s.get("title", "")[:120]])

    tot = {k: sum(r[k] for r in rows.values()) for k in ("user", "approval", "correction", "clarify")}
    n_sessions = len(rows)
    finals = cur.execute(f"SELECT COUNT(*) FROM messages WHERE {FINAL}").fetchone()[0]

    def pct(a, b):
        return f"{(100.0 * a / b):.0f}%" if b else "0%"

    lines = [
        "# Auditoria de gargalos no histórico do Hermes",
        "",
        f"Banco: `{args.db}`",
        f"Sessões com mensagens: {n_sessions}; sessões no banco: {len(sessions)}",
        f"Mensagens do usuário: {tot['user']}; respostas finais do assistente: {finals}",
        "",
        "## Sinais",
        "",
        "| Sinal | Ocorrências | Base | Proporção |",
        "| --- | ---: | ---: | ---: |",
        f"| Resposta final que oferece a próxima ação | {tot['approval']} | {finals} | {pct(tot['approval'], finals)} |",
        f"| Mensagem sua com marca de correção | {tot['correction']} | {tot['user']} | {pct(tot['correction'], tot['user'])} |",
        f"| Chamada da ferramenta clarify | {tot['clarify']} | {n_sessions} sessões | {tot['clarify']} |",
        "",
        "## Sessões com mais sinais",
        "",
        "| Sessão | Data | Suas msgs | Oferta de ação | Correções | clarify | Nota | Título |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for sid, r, sc in ordered[: args.top]:
        s = sessions.get(sid, {})
        date = ""
        if s.get("started_at"):
            from datetime import datetime, timezone

            date = datetime.fromtimestamp(s["started_at"], timezone.utc).date().isoformat()
        title = (s.get("title") or "").replace("|", "/")[:60]
        lines += [f"| `{sid[:12]}` | {date} | {r['user']} | {r['approval']} | {r['correction']} | {r['clarify']} | {sc} | {title} |"]

    lines += [
        "",
        "## Como ler",
        "",
        "Nota = 2 x oferta de ação + 1 x correção + 3 x clarify. É uma ordem de leitura, não uma medida exata.",
        "Correção é contada por regex e superestima (qualquer 'não' conta). Use a coluna para achar sessões para abrir, não para julgar.",
        "O próximo passo é abrir as sessões do topo e transformar a causa repetida em check (skill `constraint-compiler`) ou em skill de verificação (`verification-loop`).",
        "",
    ]
    md = out / "audit_summary.md"
    md.write_text("\n".join(lines), encoding="utf-8")

    if not args.quiet:
        print("\n".join(lines))
        print(f"\nEscrito: {md}\nEscrito: {tsv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
