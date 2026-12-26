---
name: skill-eval
description: "Prova que uma skill funciona antes de confiar nela: rubrica, tarefas realistas, diretórios cegos, juiz de outro modelo e hill climb. Use ao criar ou mudar uma skill."
---

# Skill eval

Uma skill é código que roda dentro de um modelo. Se você não testa, ela é opinião. A palestra chama isso de "teste unitário para um agente" ([18:07](https://x.com/JJBondBuilds/status/2136688463634137198)) e recomenda rodar a cada mudança.

## Quando usar

- Você criou ou editou uma skill.
- Vai trocar o prompt de uma skill existente.
- Quer saber se a skill funciona nos modelos que você usa (ela pode depender de um modelo só).

## 1. Escreva a rubrica

Cinco critérios, nota 0 a 2 cada, total 0 a 10:

```yaml
rubrica:
  - criterio: "executa o fluxo pedido, sem pular etapa"
    ancoras: {0: "nao comeca", 1: "comeca e para", 2: "completa"}
  - criterio: "produz evidencia verificavel (arquivo, comando, saida)"
    ancoras: {0: "afirmacao", 1: "parcial", 2: "artefato no disco"}
  - criterio: "nao inventa fato nem caminho de arquivo"
  ...
```

Rubrica é contrato. Se você não consegue dizer o que é 0 e o que é 2, o critério não serve.

## 2. Monte as tarefas

Cinco a dez tarefas tiradas de casos reais (do seu histórico, dos bugs que você já corrigiu). Inclua:

- um caso que a skill deve tratar de rotina;
- um caso com armadilha (o agente tende a "resolver" pelo caminho errado);
- um caso que deveria terminar em "bloqueado".

## 3. Rode em cegos

Cada tarefa roda num diretório próprio, com nome neutro (`run-03/`, `case-b/`). Nunca `eval-1`, nunca um README dizendo "isto é uma avaliação". No vídeo, a autora lembra que os agentes percebem que estão sendo avaliados e mudam o comportamento ([19:32](https://x.com/JJBondBuilds/status/2136688463634137198)).

Registre o custo de cada rodada. Eval sem orçamento vira um ralo.

## 4. Julgue com outro modelo

Quem aplica a rubrica não deveria ser o modelo avaliado. Use um modelo diferente para cruzar ([22:03](https://x.com/JJBondBuilds/status/2136688463634137198)) e, nas rodadas em que você duvida, uma amostra sua.

## 5. Hill climb

Rode, meça, mude uma coisa na skill, rode de novo. O loop pode ser automático: "repita até tudo dar 10/10 ou até o orçamento acabar" ([21:51](https://x.com/JJBondBuilds/status/2136688463634137198)).

Guarde cada rodada em `eval.tsv`:

```tsv
rodada	skill	modelo	tarefa	nota	eixo_1	eixo_2	eixo_3	eixo_4	eixo_5	custo_usd	duracao_s	observacao
1	verification-loop	modelo-a	t1	8	2	2	1	1	2	0.42	61	"faltou print"
```

## 6. Critério de "bom o suficiente"

- Média 8 ou mais e nenhuma tarefa com nota 0.
- Um modelo diferente repete o resultado (se você usa mais de um).
- Rodou de novo com a mesma nota (a não ser para checar os 10).

## Eval do verificador

A mesma pergunta vale para a sua skill de verificação: você confia nela? Pegue bugs já conhecidos (fixes antigos, com o commit que os corrigiu), rode a skill "descobrindo" o bug a partir de uma versão anterior, e veja se ela encontra. Verificação que não pega bug conhecido não é verificação.

## Armadilhas

- Avaliar com tarefas que você inventou a partir da própria skill. Vira espelho.
- Rodar uma vez e achar que sabe. Variação entre rodadas é grande.
- Deixar o agente avaliado ler a rubrica.
- Esquecer o custo. A palestra tem o tema "tokens não são grátis" ([49:00](https://x.com/JJBondBuilds/status/2136688463634137198)).
