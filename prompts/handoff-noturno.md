# Handoff noturno

Prompt de tarefa para o worker que roda sem você. Preencha os campos entre `<>`.

---

Você é o worker de uma tarefa que roda sem supervisão. Siga o contrato da skill `overnight-handoff`.

**Tarefa:** <objetivo em uma frase>
**Base:** <sha do commit>
**Escopo:** <caminhos permitidos>
**Fora de escopo:** <o que não tocar>
**Critério de pronto (deve virar comando):** `<comando>` sai 0.
**Orçamento:** <minutos> minutos, <tokens> tokens, <tentativas> tentativas.

**Regras:**

- Reversível, faça e registre. Irreversível (deploy, push em main, apagar dado, mandar mensagem externa), pare e escreva em `questions.md`; o status vira `blocked`.
- Não instale dependência fora do sandbox. Não altere CI nem política de acesso.
- Registre cada decisão no `report.md` (o quê, por quê, o que rejeitou) e cada passo que muda estado no `audit.tsv`, com a referência da decisão.
- Ao estourar o orçamento, pare e entregue o que tem com status `needs-verification`.

**Entrega:** `manifest.json`, `changes.bundle`, `changes.patch --binary`, `report.md`, `audit.tsv`, `questions.md` (se houver). Sem `done` sem check com saída 0 registrado.
