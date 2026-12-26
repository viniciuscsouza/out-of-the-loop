# out-of-the-loop

Skills, prompts, hooks e scripts para tirar o humano do loop de verificação dos agentes de código.

A tese vem de uma palestra de Lauren Tan ([@poteto](https://github.com/poteto)): o gargalo não é o modelo, é a verificação. Enquanto o agente não consegue rodar o que escreveu e provar que funciona, quem roda, tira print e copia o erro é você. E você vira o item mais lento da fila.

Este repositório é o kit que eu uso para mudar isso. Ele tem:

- a **análise** de todas as etapas que hoje dependem de supervisão humana, ordenadas pelo ganho esperado de automação ([docs/gargalos-humanos.md](docs/gargalos-humanos.md));
- **seis skills novas**: auditar o gargalo, fechar o loop de verificação, transformar comentário de revisão em check automático, avaliar skill com eval, entregar trabalho noturno com contrato e marcar o que não se delega;
- como **pré-requisito**, o `hardmode` do [vstack](https://github.com/viniciuscsouza/vstack), dono do `create-verification-skill` e do `maintain-verification-skill`;
- **prompts** prontos para delegar sem pedir permissão a cada passo;
- **um hook de guarda** que bloqueia padrões banidos no momento da escrita e no pre-commit;
- **um script de auditoria** que mina o histórico do Hermes e mede onde o humano ainda é chamado.

## Ordem de leitura

1. [docs/gargalos-humanos.md](docs/gargalos-humanos.md): o ranking e o fluxo de cada etapa.
2. [docs/instalacao.md](docs/instalacao.md): como instalar na sua máquina, no Cursor, no Claude Code, no Codex ou no Hermes.
3. O `SKILL.md` da skill que você vai usar.

## O ranking em uma linha

| # | Etapa | Ganho | Automatiza | Fica com o humano |
| --- | --- | --- | --- | --- |
| 1 | Verificar a mudança no app real | muito alto | skill de verificação + mapa de features | aceitar o "feito" em mudança de risco |
| 2 | Triar e reproduzir relato de bug | alto | agente reproduz sozinho antes de abrir PR | prioridade do bug |
| 3 | Revisar PR antes do merge | alto | gate duro + evidência + auto-merge de baixo risco | arquitetura e risco |
| 4 | Cobrar a mesma convenção N vezes | alto | compilador, lint, CI, teste de arquitetura, hook | decidir a regra |
| 5 | Manter o mapa de features | médio | `maintain-verification-skill` (hardmode) no mesmo PR | nada |
| 6 | Avaliar se a skill funciona | médio | eval com juiz cego e hill climb | escrever a rubrica |
| 7 | Transformar falha do agente em skill | médio | mina traces e propõe o rascunho | curadoria |
| 8 | Decidir o que fazer e escrever a spec | manter | assinatura de contrato e critério de pronto | sempre humano |
| 9 | Aprovar irreversível, custo, credencial | manter | gate e orçamento | sempre humano |

Detalhe de cada linha, com marcação de tempo do vídeo, em [docs/gargalos-humanos.md](docs/gargalos-humanos.md).

## Skills

| Skill | Para quê |
| --- | --- |
| [`bottleneck-audit`](skills/bottleneck-audit/SKILL.md) | achar onde o humano ainda é chamado, medir pelo histórico e ranquear |
| [`verification-loop`](skills/verification-loop/SKILL.md) | o loop executar, verificar, corrigir, re-verificar com evidência |
| [`constraint-compiler`](skills/constraint-compiler/SKILL.md) | comentário de revisão repetido vira lint, CI ou teste que falha sozinho |
| [`skill-eval`](skills/skill-eval/SKILL.md) | provar que a skill funciona antes de confiar nela |
| [`overnight-handoff`](skills/overnight-handoff/SKILL.md) | o contrato de uma tarefa que roda sem você |
| [`human-gates`](skills/human-gates/SKILL.md) | o que não se delega e como dizer "não" em vez de perguntar |
| `hardmode` (vstack) | `workflows/create-verification-skill` e `maintain-verification-skill`: construir e manter a skill de verificação do seu app |

## Pré-requisito

Criar e manter a skill de verificação do app mora no `hardmode`, do [vstack](https://github.com/viniciuscsouza/vstack). Ele é base, não cópia. Instale o vstack (`docs/instalacao.md`) ou use o perfil `dev`, que já o tem.

## Estrutura

```
docs/       análise e instalação
skills/     as skills (SKILL.md + scripts + references)
prompts/    prompts prontos para copiar
hooks/      guarda de padrões e pre-commit
```

## Créditos

Ver [CREDITS.md](CREDITS.md). MIT.

## Estado

v0.1, 26/12/2026. A tabela de prioridades é uma proposta; a ordem pode mudar quando você rodar `bottleneck-audit` no seu próprio histórico. O teste que decidiu manter o vstack como base (e não publicar estas skills no catálogo dele) está em [docs/teste-vstack.md](docs/teste-vstack.md).
