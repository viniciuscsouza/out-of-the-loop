---
name: human-gates
description: "Diz o que não se delega e como o agente deve agir quando a decisão é humana: agir no reversível, parar no irreversível com pergunta escrita, respeitar orçamento."
---

# Human gates

A política que faz o agente parar de perguntar "posso?" a cada passo e parar de verdade quando precisa. A ideia vem do princípio "never block on the human" do brainmaxxing da [Lauren Tan](https://github.com/poteto/brainmaxxing): o humano supervisiona de forma assíncrona; ação reversível se faz, ação irreversível se pergunta.

## A regra em uma frase

**Reversível: faça e mostre. Irreversível: pare e escreva a pergunta.**

## Reversível (seguir sem perguntar)

- escrever, editar e apagar arquivo dentro do worktree;
- criar branch, commit, abrir PR de rascunho;
- rodar teste, lint, build;
- instalar dependência de desenvolvimento no sandbox;
- criar um arquivo de relatório, um issue ou uma nota.

Se o erro custa minutos para desfazer, não vale interromper.

## Irreversível (parar, sempre)

- deploy, migration em produção, remoção de dado;
- force-push, reescrever histórico compartilhado, apagar branch protegida;
- enviar mensagem externa (e-mail, Slack, comentário em issue de terceiro);
- gastar além do orçamento, trocar credencial, rotacionar segredo;
- mudar preço, permissão, acesso.

Aqui a pausa não é lentidão, é seguro.

## Como parar

Não deixe o agente fazer uma pergunta solta no meio do texto. O bloqueio tem forma:

```markdown
## Bloqueado
- ação: <a ação que não posso fazer sozinho>
- por quê: <o efeito irreversível e o escopo>
- opções: <A, B, custo de cada>
- minha recomendação: <A, e o motivo>
- o que já está pronto: <branch, arquivos, checks>
```

O status da tarefa vira `blocked` (ver `overnight-handoff`). O trabalho reversível já feito fica no branch.

## Orçamento

Toda tarefa autônoma tem limite escrito antes de começar: tempo, tokens, dinheiro, número de tentativas. Estourar o limite é motivo de parada e relatório, não de "só mais uma rodada".

## Default

Quando a dúvida é sobre o que o usuário quer, e não sobre o que é seguro fazer, escolha a interpretação mais provável, registre a suposição no relatório e siga. A pergunta volta depois, na revisão.

## Sinais de que a política está errada

- O agente pede aprovação para escrever um arquivo.
- O agente executa deploy "porque os testes passaram".
- A tarefa acaba sem dizer o que ficou decidido por suposição.

## Onde isso encosta no resto

- `verification-loop`: a evidência é o que transforma "feito" em "feito".
- `overnight-handoff`: o status `blocked` e o `questions.md` usam o formato desta skill.
- `constraint-compiler`: se a pergunta humana é sempre a mesma, ela deve virar check, não pergunta.
