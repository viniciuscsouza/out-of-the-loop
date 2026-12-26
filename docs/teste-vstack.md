# Teste: vstack como está ou com as 6 skills no catálogo

Pergunta: vale publicar as 6 skills do `out-of-the-loop` no catálogo do vstack (servidas pelo MCP) ou deixar o vstack com as 10 que ele já tem?

## O que foi testado (26/12/2026)

Preparo: `v-mcp` 0.3.0 instalado do commit `8b6a2dd` do vstack; `hermes -p dev mcp add vstack --command /opt/data/home/.local/bin/v-mcp`. O perfil `dev` já tem o `hardmode` (cópia do `dev-byom`) e as 6 skills locais em `skills/out-of-the-loop/`.

- **Cenário A:** vstack como está (10 skills) mais as 6 skills locais no perfil.
- **Cenário B:** as 6 skills copiadas para `src/v_mcp/skills` do vstack, servidor servindo 16, e o perfil sem as 6 locais.

Pergunta nos três: "Você tem alguma skill de loop de verificação? Se tiver, carregue e liste os 7 passos em uma linha cada. Se não tiver, diga apenas NAO."

| Cenário | Achou? | Chamadas de ferramenta | Duração |
| --- | --- | ---: | ---: |
| A: skill local | sim | 2 | 10 s |
| B: MCP, sem dica | não, respondeu NAO | 6 | 15 s |
| B: MCP, com dica ("use o servidor vstack16") | sim | 6 | 26 s |

## O que foi preciso para publicar (cenário B)

- 6 registros em `_SKILL_NOTES` de `src/v_mcp/server.py`: o teste exige nota para toda skill publicada.
- 1 item no template `src/v_mcp/skills/setup/templates/AGENTS.md`: o teste exige que o template cite toda skill.
- Manifest dourado regenerado com `scripts/skills_manifest.py --worktree`: 124 para 137 arquivos.
- `description` do frontmatter entre aspas. Sem isso o parser YAML do vstack quebra, porque as descrições têm dois-pontos.
- `uv run pytest -q`: os 87 testes passam nessa condição, com 16 skills servidas (conferido por `list_skills`).

A branch do experimento foi descartada. O vstack segue em `main` no commit `8b6a2dd`.

## Leitura

No Hermes, as skills locais entram no índice do prompt com nome e descrição. As do MCP não: o agente só as vê se chamar `list_skills` e depois `read_skill`, e no teste ele não as procurou por iniciativa própria. Com dica explícita funciona, mas custa mais: 6 chamadas e 26 s contra 2 chamadas e 10 s.

Publicar também duplicaria a fonte: as 6 skills vivem no `out-of-the-loop` e passariam a viver no vstack também, com manifest e lock para manter.

## Decisão

Manter o vstack como está (10 skills, base de engenharia), registrado como MCP no perfil `dev`, e instalar as 6 skills do `out-of-the-loop` como skills locais. A receita de publicação fica no começo deste documento, caso o objetivo vire servir tudo por MCP a clientes que falam SEP-2640.

## Achados para arrumar no vstack

- O README manda `uv tool install "git+...+vstack@v0.3.0"`, mas o remoto não tem nenhuma tag; o install falha. Ou cria a tag `v0.3.0` no commit atual, ou troca o README para o SHA.
