---
name: verification-loop
description: "Fecha o loop de verificação de uma mudança: critério de pronto executável, evidência no app real, correção e re-verificação. Use quando o agente termina uma mudança e alguém precisa provar que ela funciona."
---

# Verification loop

Use quando o agente termina uma mudança e a resposta natural seria "abri aqui e está ok" ou "deve funcionar". O loop troca a sua conferência manual por evidência que o próprio agente coleta.

## A regra

Não existe "pronto" sem evidência. Compilar, passar teste com mock e "eu li o código" não contam. A prova é produzida na superfície real: o app rodando, a CLI executada, a resposta HTTP, o trace.

O princípio do [hardmode](../../README.md) vale aqui: prove na superfície real; nunca trate "compila" como prova de ausência de bug.

## Antes: escreva o critério de pronto

Em uma a três linhas, cada uma um comando ou uma observação verificável:

- ao abrir `/settings`, salvar o nome mostra `Saved` e o valor persiste depois do reload;
- `pytest -q tests/test_parser.py` sai 0 e o caso `linha vazia` passa;
- `curl -s localhost:3000/health` devolve `{"ok":true}`.

Critério que não vira comando nem observação não é critério, é opinião.

## O loop

1. **Executar.** A menor mudança que atende ao critério.
2. **Preparar.** Suba a instância limpa: reset do banco, cache limpo, seed, `doctor`. Testar em estado sujo produz falha falsa.
3. **Dirigir.** Rode o roteiro do mapa de features: caminho de sucesso mais os caminhos de erro, cancelamento, vazio e persistência que a mudança pode afetar.
4. **Coletar evidência.** Print, asserção de DOM, resposta de rede, exit code, trace, log. Grave o arquivo e guarde o caminho.
5. **Comparar.** Esperado contra observado. Falha é dado; "tentei outra coisa e pareceu melhorar" não é.
6. **Corrigir.** Com a evidência em mãos.
7. **Re-verificar.** O mesmo roteiro de novo. O ciclo só fecha com evidência nova.

## Saída

- **Veredito:** passou, falhou ou bloqueado.
- **Verificações:** comando, resultado e caminho da evidência, uma linha cada.
- **Se falhou:** o que mudou desde a última execução.
- **Se bloqueou:** o que falta e por quê.

## Mapa de features

Um arquivo por área (não uma wiki, não um documento de 500 linhas). Cada arquivo responde quatro perguntas:

1. o que existe, do ponto de vista do usuário;
2. como o usuário chega até aqui;
3. como dirigir em comandos exatos;
4. o que costuma mentir (o seletor que muda, o dado que fica em cache, o estado que vaza entre testes).

O `features/README.md` é a ordem de varredura para uma regressão ampla.

O mapa é atualizado no mesmo PR que muda a interface. Skill que não é mantida apodrece e volta a te chamar.

## Construir a skill de verificação do seu app

Use o workflow `create-verification-skill` do `hardmode` (vstack): ele explora o código e monta o mapa inicial. Para manter, `maintain-verification-skill`, do mesmo `hardmode`. Se o hardmode não estiver carregado, carregue antes.

## Armadilhas

- Testar em estado sujo. Rode o reset antes.
- Evidência só no texto do chat. Salve o arquivo, para o revisor poder abrir.
- "Deve funcionar", "provavelmente". Proibido.
- Teste unitário com mock como prova de UI. Ele não cobre o que quebrou.
- Rodar só o caminho de sucesso. Regressão aparece no caminho de erro.
- Pular o re-verificar depois de corrigir. O bug volta e ninguém percebe.
- Aceitar o resumo do agente como verificação. Evidência é artefato, não frase.
