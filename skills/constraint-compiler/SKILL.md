---
name: constraint-compiler
description: "Transforma um comentário de revisão repetido em um check automático (compilador, lint, CI, teste de arquitetura ou hook) que falha sozinho. Use quando você comenta a mesma coisa em mais de um PR."
---

# Constraint compiler

Um comentário de revisão que você repete é um pedido de automação. Enquanto a regra mora na sua cabeça, você é o linter. Esta skill compila a regra para uma máquina que diz "não" sem você.

## Quando usar

- Você comentou a mesma coisa em dois PRs ou mais.
- O agente errou a mesma coisa depois de "corrigido".
- Uma revisão humana pega uma falha que um teste deixou passar.

## A escada (do mais forte ao mais fraco)

| Nível | Mecanismo | Quando funciona | Exemplo |
| --- | --- | --- | --- |
| 1 | **Eliminar** | o problema deixa de existir | apagar o endpoint legado em vez de proibir seu uso |
| 2 | **Compilador / tipo** | estados ilegais ficam irrepresentáveis | union em vez de boolean para status |
| 3 | **CI / análise estática** | precisa barrar o merge | lint, dependency-cruiser, teste de arquitetura |
| 4 | **Hook na escrita / pre-commit** | precisa barrar antes do push | `pre_tool_call` do Hermes, `pre-commit` do git |
| 5 | **Texto de skill / regra** | conselho, não barreira | "prefira X a Y" |
| 6 | **Revisão humana** | última linha | tudo o que ainda depende de você |

Você quer estar o mais alto possível. Nível 5 e 6 são o que a palestra chama de "soft": o agente esquece ([45:08](https://x.com/JJBondBuilds/status/2136688463634137198)).

## Procedimento

1. **Capture a regra** numa frase imperativa: "não importe `electron-main` dentro de `electron-renderer`".
2. **Ache o nível** na escada. Vale subir um degrau se o custo for pequeno.
3. **Escreva o caso negativo primeiro**: um trecho mínimo que deve falhar. O check nasce com um teste que prova que ele funciona.
4. **Implemente o check** (veja [references/exemplos.md](references/exemplos.md)).
5. **Rode contra o código atual**: o caso negativo falha, o resto passa. Se o resto falha, o check está errado, não o código.
6. **Documente** a regra num lugar que o agente lê (`AGENTS.md`, skill do projeto) e **retire o texto antigo** que pedia a mesma coisa.
7. **Apague a regra** da sua lista mental: a partir daqui quem cobra é o CI.

## Critério de pronto

- Existe um comando que falha quando a regra é violada, e o valor de saída é diferente de zero.
- O comando faz parte do fluxo padrão (CI, pre-commit, build), não só da sua memória.
- Um caso negativo está no repositório.
- A regra aparece uma vez só, no lugar certo.

## Exemplos de alvo

- proibir `useEffect` no projeto ([39:01](https://x.com/JJBondBuilds/status/2136688463634137198));
- proibir comentário narrativo em código novo ([39:37](https://x.com/JJBondBuilds/status/2136688463634137198));
- barrar import cruzado entre `main` e `renderer` ([42:16](https://x.com/JJBondBuilds/status/2136688463634137198));
- exigir verificação anexada em PR que toca interface.

## Templates

- `hooks/guard.py` neste repo: bloqueia padrão banido no `write_file`/`patch` do Hermes e no `pre-commit`.
- `hooks/.agent-guard.example.json`: o arquivo de regras.
- `references/exemplos.md`: regra de ESLint, teste de arquitetura em Python e comando de CI.

## Não faça

- Não crie uma regra por conversa. Regra sem caso negativo vira barulho.
- Não coloque a regra em três lugares. Um dono só.
- Não use texto de skill como substituto de teste. Texto ajuda; teste decide.
