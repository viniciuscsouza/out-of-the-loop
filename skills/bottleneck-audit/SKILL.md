---
name: bottleneck-audit
description: "Acha onde o humano ainda é chamado no fluxo de um agente, mede pelo histórico e ranqueia o que automatizar primeiro. Use quando você quer parar de ser o gargalo."
---

# Bottleneck audit

Auditoria em cinco passos para responder "onde eu ainda sou chamado?" e "o que eu automatizo primeiro?".

O ranking estático de [docs/gargalos-humanos.md](../../docs/gargalos-humanos.md) é o ponto de partida. Esta skill troca o palpite pelos seus dados.

## 1. Listar as etapas

Percorra o caminho de uma tarefa, do pedido ao merge, e marque cada ponto onde uma pessoa age:

- quem decide o que fazer;
- quem escreve o pedido;
- quem revisa a spec;
- quem verifica se funciona;
- quem lê o diff;
- quem cobra convenção;
- quem aprova o irreversível.

Se você não sabe responder "quem agiu aqui?", a etapa não existe e pode ser ignorada.

## 2. Medir

Rode o script no banco do Hermes (somente leitura):

```bash
python3 scripts/audit_sessions.py --db ~/.hermes/state.db --out audit/
```

Ele escreve `audit/audit_summary.md` e `audit/audit_sessions.tsv` com três sinais por sessão:

- **oferta de ação**: resposta final que termina em "quer que eu...?", "posso...?" (você dando a decisão de volta para o humano);
- **correção**: mensagem do usuário com "não", "errado", "refaz", "de novo";
- **clarify**: chamada da ferramenta de pergunta ao humano.

Sem Hermes à mão, use o equivalente: lista de comentários de revisão, export do Slack, histórico do chat do Cursor.

## 3. Ranquear

Para cada etapa, estime:

- **frequência**: quantas vezes por semana;
- **custo**: minutos por ocorrência;
- **automatizável**: 0 a 100%;
- **risco**: o que acontece se o agente errar sozinho.

Ganho esperado = frequência x custo x automatizável / (1 + risco).

## 4. Escolher o mecanismo

| Tipo de problema | Mecanismo | Skill |
| --- | --- | --- |
| "Não sei se funciona" | verificação executável | `verification-loop` |
| "Eu comento a mesma coisa" | check automático | `constraint-compiler` |
| "A skill talvez não funcione" | eval | `skill-eval` |
| "O agente para a cada decisão" | política de reversível x irreversível | `human-gates` |
| "Ninguém verifica o mapa" | manutenção no mesmo PR | `maintain-verification-skill` (hardmode) |

## 5. Entregar

Termine com a tabela atualizada: etapa, ganho, esforço, o que automatiza, o que fica com o humano, e o artefato. Se só cabe ao humano, escreva isso e diga por quê.

## Saída

- O TSV e o resumo do script.
- O ranking em markdown.
- As três primeiras automações com dono e prazo.

## Armadilhas

- Medir só o que é fácil de medir. O arquivo de logs só conta o que passa por ele; a revisão de código não aparece em nenhum banco.
- Automatizar a etapa de maior custo sem estar na de maior ganho. Frequentemente a verificação é o item 1.
- Contar a mesma correção duas vezes. Um "não" pode ser concordância ("não, isso mesmo").
- Pular a etapa 4. Sem escolher o mecanismo, vira mais uma skill de texto que ninguém obedece.
