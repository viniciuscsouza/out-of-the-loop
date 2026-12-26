---
name: overnight-handoff
description: "Contrato para uma tarefa que roda sem você: o que entra (tarefa, base, critérios, orçamento), o que sai (manifesto, bundle, relatório, auditoria) e como o seu agente local aplica o resultado sem improvisar."
---

# Overnight handoff

Uma tarefa delegada para rodar de madrugada só é útil se o resultado chegar em forma aplicável e auditável. Esta skill define o contrato dos dois lados: quem envia e quem devolve.

## O que entra (lado de cá)

1. **Tarefa** com objetivo, escopo, fora de escopo e critério de pronto executável (comando). Se o critério não vira comando, não envie.
2. **Base**: um commit identificado por SHA. Decida o que fazer com trabalho não commitado (o normal é commitá-lo num branch WIP antes).
3. **Código**: um `git bundle` do branch (arquivo único, com histórico), ou push para um remoto que o worker alcança. Evite `git archive`: perde histórico e dificulta `git apply --3way`.
4. **Segredos**: só o que é de build ou de teste, com TTL. Nunca credencial de produção. Montados em arquivo, não em variável de ambiente.
5. **Orçamento**: tempo máximo, limite de tokens, limite de tentativas.

O worker nunca precisa alcançar a sua máquina. A direção é você empurrar, ele buscar.

## O que sai (lado de lá)

| Artefato | Para quê |
| --- | --- |
| `manifest.json` | a espinha: base, branch, status, arquivos, checks, custo, sha256 dos artefatos |
| `changes.bundle` | commits de verdade; aplicar com `git fetch`, não com `patch` na mão |
| `changes.patch` | diff legível, com `--binary`, para revisão humana |
| `report.md` | o que fez, por quê, o que não fez, o que ficou incerto |
| `audit.tsv` | uma linha por passo relevante: quando, o quê, comando, saída, duração |
| `apply.md` | as instruções para o seu agente local, com pré-condições que falham fechado |

Status possíveis: `done` (checks verdes), `needs-verification` (mudou código, não conseguiu rodar o check), `blocked` (parou com uma pergunta escrita), `failed`.

## O que vai dentro de cada um

`manifest.json` (veja `templates/manifest.example.json`):

```json
{
  "task": "corrigir parser de linha vazia",
  "base": "9a1c2b3...",
  "branch": "agent/parser-linha-vazia",
  "status": "done",
  "checks": [{"cmd": "pytest -q tests/test_parser.py", "exit": 0}],
  "changed_files": ["src/parser.py", "tests/test_parser.py"],
  "budget": {"minutes": 120, "tokens_used": 180000, "cost_usd": 0.34},
  "artifacts": {"changes.bundle": "sha256:...", "report.md": "sha256:..."}
}
```

`report.md` tem ordem fixa: objetivo, plano, decisões com alternativas rejeitadas, mudanças por arquivo, checks executados e resultado, riscos e incertezas, o que não foi feito, perguntas.

`audit.tsv`:

```tsv
ts	kind	step	tool	command	exit	duration_s	tokens	cost_usd	decision_ref
2026-12-26T02:10:03Z	edit	3	write_file	src/parser.py		0.4	900	0.002	D1
2026-12-26T02:11:40Z	check	4	terminal	pytest -q tests/test_parser.py	0	11.2	0	0	D1
```

Uma linha por passo que muda estado ou decide algo. Toda linha leva a referência da decisão no `report.md`.

## Como o seu agente local aplica

1. Confira `manifest.json` e o status. `blocked` e `failed` não se aplicam; vira leitura.
2. Verifique que o `base` existe no seu repositório (`git cat-file -e <sha>^{commit}`). Se não existe, pare.
3. Rode `scripts/apply_handoff.sh <pasta-do-handoff> <seu-repo>`: ele busca o bundle e cria um worktree em cima da base.
4. Rode os checks do manifesto nesse worktree. Se o check falhar, não faça merge; devolva a divergência.
5. Só então faça o merge (ou cherry-pick) e rode os checks de novo no branch de destino.
6. Leia o `report.md` antes de aprovar. Não peça ao agente para resumir o próprio trabalho.

## Regras do lado do worker

- Nunca `push` em `main`, nunca deploy, nunca credencial de produção.
- Um lease por tarefa (chave idempotente) para não duplicar a execução se reiniciar.
- Antes de cada ação irreversível, pare e escreva em `questions.md`. O status vira `blocked`.
- Orçamento estourado é motivo de parada, não de "mais um pouquinho".
- Sem `done` sem evidência: o check tem que ter saído 0 e estar no `audit.tsv`.

## Scripts

- `scripts/make_bundle.sh <repo> <saida> [ref]`: cria `changes.bundle` e `base.json`.
- `scripts/apply_handoff.sh <handoff> <repo>`: busca o bundle em `refs/remotes/handoff/*` e cria um worktree.

## Referência

Este contrato nasceu da discussão sobre um agente de madrugada; os quatro padrões (execução durável, idempotência, cold start, compensação) estão em [docs/gargalos-humanos.md](../../docs/gargalos-humanos.md).
