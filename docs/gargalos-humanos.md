# Onde o humano fica no meio do caminho

Análise da palestra de Lauren Tan (@poteto) sobre como o time dela usa agentes para escrever código, publicada em dezembro de 2026 ([vídeo](https://x.com/JJBondBuilds/status/2136688463634137198), 56 min, transcrição automática). As marcações de tempo apontam para o trecho do vídeo. O vídeo é uma entrevista; os slides e as ferramentas citadas são do ecossistema dela ([pstack](https://github.com/cursor/plugins/tree/main/pstack), [poteto/how](https://github.com/poteto/how) e [poteto/brainmaxxing](https://github.com/poteto/brainmaxxing)).

O objetivo deste documento é simples: listar tudo o que ainda depende de uma pessoa, ordenar pelo que dá mais retorno ao sair do meio, e dar um fluxo para cada item. O que já existe de artefato neste repositório está mapeado em [O que este repo entrega](#o-que-este-repo-entrega).

---

## 1. A tese

O gargalo não é o modelo. É a verificação.

> "A skill mais importante que você deve ter na caixa de ferramentas é verificação: a capacidade de o agente rodar o código, tirar trace de CPU, heap snapshot, abrir um simulador de iOS, e realmente testar e verificar o próprio trabalho." ([06:07](https://x.com/JJBondBuilds/status/2136688463634137198))

Sem isso, quem executa, tira o print e cola o console error é a pessoa. Ela chama isso de "você é o verificador" ([09:02](https://x.com/JJBondBuilds/status/2136688463634137198)) e o resultado é sempre o mesmo: um agente por vez, você olhando cada saída, nenhum paralelismo.

O alvo declarado da autora: acordar com cerca de 20 PRs já mergeados por agentes, e não precisar ler o código antes ([04:14](https://x.com/JJBondBuilds/status/2136688463634137198), [35:03](https://x.com/JJBondBuilds/status/2136688463634137198)).

## 2. O mecanismo, em cinco peças

1. **Skill de verificação com mapa de features.** O agente ganha um CLI para subir o app, dirigir a interface e coletar evidência. O mapa de features diz o que existe, como o usuário chega, como dirigir e o que costuma mentir ([11:38](https://x.com/JJBondBuilds/status/2136688463634137198)). É um arquivo por área, não uma wiki. O pstack traz `create-verification-skill` e `maintain-verification-skill` ([13:37](https://x.com/JJBondBuilds/status/2136688463634137198)).
2. **Eval de skill.** Um teste unitário para a skill: você dá uma rubrica, roda N tarefas em diretórios isolados com nomes que não revelam que é uma avaliação, e um modelo juiz diferente do avaliado dá a nota ([18:07](https://x.com/JJBondBuilds/status/2136688463634137198)). Dá para "subir a colina" rodando em loop até a nota chegar ao teto ([21:51](https://x.com/JJBondBuilds/status/2136688463634137198)).
3. **Restrição dura como cultura.** Três camadas, da mais forte para a mais fraca ([45:08](https://x.com/JJBondBuilds/status/2136688463634137198)): arquitetura (o jeito convencional de fazer é o caminho mais curto), CI e análise estática (deixam o build vermelho), e regras, skills e review automático (são suaves e o agente esquece).
4. **Automação de entrada.** Um agente pega relatos de bug saídos de um canal, sobe um desktop na nuvem, usa a mesma skill de verificação para reproduzir e diz se ainda existe. O caso da palestra se chama Benny ([25:44](https://x.com/JJBondBuilds/status/2136688463634137198)).
5. **Escada de confiança.** Não se pula degrau: você começa com um agente e observa tudo, passa a verificar sozinho, depois escala para muitos agentes e só no fim deixa o merge automático ([28:16](https://x.com/JJBondBuilds/status/2136688463634137198)).

A frase que resume a filosofia: "o caminho mais curto é o melhor caminho" ([44:18](https://x.com/JJBondBuilds/status/2136688463634137198)). Em vez de pedir ao agente que não faça a coisa errada, faça a coisa certa ser a mais fácil.

## 3. O ranking

Critério: ganho = quanto tempo e atenção a automação devolve por semana, considerando frequência, custo de cada ocorrência e risco. Estágio 1 significa "o humano já não é chamado"; 2 é "é chamado para aprovar o que veio pronto".

| # | Etapa | Onde está no vídeo | Ganho | Esforço | Automatiza | Humano decide |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Verificar a mudança no app real | [06:07](https://x.com/JJBondBuilds/status/2136688463634137198), [09:02](https://x.com/JJBondBuilds/status/2136688463634137198) | muito alto | alto | skill de verificação, mapa de features, evidência | aceitar o "feito" em mudança de risco |
| 2 | Triar e reproduzir relato de bug | [25:44](https://x.com/JJBondBuilds/status/2136688463634137198) | alto | médio | agente reproduz e classifica sozinho | prioridade do bug |
| 3 | Revisar PR antes do merge | [04:14](https://x.com/JJBondBuilds/status/2136688463634137198), [35:03](https://x.com/JJBondBuilds/status/2136688463634137198) | alto | alto | gate duro, evidência, auto-merge de baixo risco | risco e arquitetura |
| 4 | Cobrar a mesma convenção N vezes | [39:01](https://x.com/JJBondBuilds/status/2136688463634137198), [47:17](https://x.com/JJBondBuilds/status/2136688463634137198) | alto | baixo | compilador, lint, CI, teste de arquitetura, hook | decidir a regra uma vez |
| 5 | Manter o mapa de features vivo | [13:37](https://x.com/JJBondBuilds/status/2136688463634137198) | médio | baixo | `maintain-verification-skill` no mesmo PR | nada |
| 6 | Avaliar se a skill funciona | [18:07](https://x.com/JJBondBuilds/status/2136688463634137198), [21:51](https://x.com/JJBondBuilds/status/2136688463634137198) | médio | médio | runner, juiz cego, hill climb | escrever a rubrica |
| 7 | Transformar falha do agente em skill | [20:33](https://x.com/JJBondBuilds/status/2136688463634137198) | médio | médio | mina trace e rascunha a skill | curadoria |
| 8 | Decidir o que fazer e escrever a spec | [00:49](https://x.com/JJBondBuilds/status/2136688463634137198) | manter | baixo | spec-first assistida | sempre humano |
| 9 | Aprovar irreversível, custo e credencial | [49:00](https://x.com/JJBondBuilds/status/2136688463634137198) | manter | baixo | gate, orçamento, allowlist | sempre humano |

Por que a verificação é a número 1: ela aparece em toda tarefa, e o próprio vídeo diz que é o passo mais lento porque "espera por um humano". Automatizar a verificação destrava o resto (revisão, triagem, merge).

Por que a número 4 sobe tanto: ela é a única que se paga com uma decisão. Cada comentário de revisão que você repete é um voto a favor de uma regra; enquanto a regra não existe, você paga de novo a cada PR ([47:17](https://x.com/JJBondBuilds/status/2136688463634137198)).

## 4. Os fluxos, etapa por etapa

Cada fluxo tem o mesmo desenho: executar, verificar, corrigir, re-verificar. O que muda é quem executa e o que serve de prova.

### 4.1 Verificar a mudança no app real

**Hoje.** O agente termina, você abre o dev build, clica, vê que está quebrado, tira print, cola o erro, espera. Repete.

**Fluxo.**

1. Executar: o agente implementa e declara o critério de pronto como comandos.
2. Verificar: a skill de verificação sobe o app limpo (`doctor`), dirige o fluxo descrito no mapa de features, e salva evidência: print, asserção de DOM, rede, trace, round-trip.
3. Corrigir: com a evidência em mãos, o agente corrige sem adivinhar. Sem evidência, ele não tem permissão de dizer "está funcionando".
4. Re-verificar: roda o mesmo roteiro. O ciclo só fecha com a evidência anexada ao PR.

**Vira skill.** `verification-loop` (novo) mais as duas do pstack.

**Vira check automático.** `pre_verify` e o critério de pronto do PR; o merge só passa com a evidência.

**Humano decide.** Se a evidência prova o que você queria. Em mudança de risco, você aprova.

### 4.2 Triar e reproduzir relato de bug

**Hoje.** Um print truncado, "???", e você gasta uma hora para descobrir que o bug já foi corrigido.

**Fluxo.**

1. Executar: o relato entra na fila; o agente mapeia para uma área do mapa de features e reproduz na instância dele.
2. Verificar: o resultado é uma de três respostas: reproduz na base, já foi corrigido na base, não reproduz (com evidência).
3. Corrigir: se reproduz, gera o diff e o teste de regressão.
4. Re-verificar: a verificação roda de novo, agora contra o diff.

**Vira skill.** prompt `prompts/triagem-de-bug.md` e o `verification-loop`.

**Vira check automático.** Um agente em execução periódica que responde no próprio relato; o veredito é escrito.

**Humano decide.** A prioridade do bug e a correção de produto.

### 4.3 Revisar PR antes do merge

**Hoje.** Você lê tudo. O vídeo chama isso de "code review land" ([47:17](https://x.com/JJBondBuilds/status/2136688463634137198)): a pior forma de manter invariantes, porque é a única que depende de você estar disponível.

**Fluxo.**

1. Executar: o agente abre PR pequenos e atômicos (50 a 1000 linhas, divididos quando passa disso).
2. Verificar: testes, lint, tipos, testes de arquitetura, verificação de comportamento e revisão automática. Tudo vermelho barra o PR.
3. Corrigir: o agente lê o feedback e arruma.
4. Re-verificar: os gates rodam sozinhos. Só então passa.

**Vira skill.** `human-gates` e `constraint-compiler`.

**Vira check automático.** Branch protegida, required checks, auto-merge habilitado por classe de risco.

**Humano decide.** Merges de alto risco (dados, migração, auth, pagamento) e o que fica fora do auto-merge.

### 4.4 Cobrar a mesma convenção N vezes

**Hoje.** Você comenta "não use useEffect", "não deixe comentário", "não importe main no renderer" em cada PR ([39:01](https://x.com/JJBondBuilds/status/2136688463634137198), [39:37](https://x.com/JJBondBuilds/status/2136688463634137198), [42:16](https://x.com/JJBondBuilds/status/2136688463634137198)).

**Fluxo.**

1. Executar: o comentário de revisão é a entrada. Nada resta em prosa.
2. Verificar: escolher a classe da regra na escada: eliminar > compilador > CI e análise estática > hook na escrita > texto de skill > revisão humana.
3. Corrigir: escrever o check (com um caso negativo que deve falhar) e o padrão de texto.
4. Re-verificar: o check falha no caso negativo, passa no código atual, e a regra antiga sai do documento.

**Vira skill.** `constraint-compiler`.

**Vira check automático.** ESLint ou regra de compilador, teste de arquitetura, hook `pre_tool_call`, `pre-commit`.

**Humano decide.** Uma vez, por regra. Depois nunca mais.

### 4.5 Manter o mapa de features vivo

**Hoje.** O mapa envelhece, o agente clica em botão que não existe mais, e você perde a confiança.

**Fluxo.**

1. Executar: todo PR que muda a interface atualiza o arquivo da feature no mesmo PR.
2. Verificar: `maintain-verification-skill` audita cobertura: um leitor por feature, depois um passe ao vivo.
3. Corrigir: o passe devolve `clean`, `drift` ou `gap`, e o ajuste sai no mesmo PR.
4. Re-verificar: o passe roda de novo depois do ajuste.

**Vira skill.** `maintain-verification-skill` (pstack).

**Vira check automático.** `doctor` no CI, checagem de que a área alterada no diff tem arquivo de feature.

**Humano decide.** Nada. Só revisa o PR de documentação.

### 4.6 Avaliar se a skill funciona

**Hoje.** Você acha que a skill funciona porque viu alguns casos bons.

**Fluxo.**

1. Executar: um coordenador escreve a rubrica (5 critérios, nota 0 a 2) e cria N tarefas realistas.
2. Verificar: cada tarefa roda num diretório isolado, com nome que não indica avaliação; um modelo juiz diferente do avaliado dá as notas; você confere amostras.
3. Corrigir: o loop faz hill climb: roda, mede, ajusta a skill, roda de novo.
4. Re-verificar: só para quando a nota bate o teto ou o custo estoura.

**Vira skill.** `skill-eval` e `prompts/juiz-de-eval.md`.

**Vira check automático.** Execução ao mudar a skill; registra `eval.tsv` com nota e custo.

**Humano decide.** A rubrica e o que conta como "bom o suficiente".

### 4.7 Transformar falha do agente em skill

**Hoje.** Você assiste o agente errar, lê os tool calls, e escreve a skill de cabeça.

**Fluxo.**

1. Executar: o agente erra. O trace e as mensagens ficam guardados.
2. Verificar: um passe lê os traces da semana e procura falhas repetidas (mesma causa em 2 ou mais sessões).
3. Corrigir: cada falha vira um rascunho de skill com gatilho, regra e caso negativo.
4. Re-verificar: o rascunho passa por `skill-eval` antes de entrar.

**Vira skill.** prompt `prompts/falha-vira-skill.md`.

**Vira check automático.** Um relatório periódico de falhas repetidas (cron).

**Humano decide.** O que entra e o que é ruído.

### 4.8 Decidir o que fazer e escrever a spec

**Hoje.** Você decide. O vídeo defende gerar a spec e revisar a spec antes de gerar código ([00:49](https://x.com/JJBondBuilds/status/2136688463634137198)).

**Fluxo.**

1. Executar: o agente rascunha a spec e o plano de verificação.
2. Verificar: você lê a spec, não o código.
3. Corrigir: a spec muda conforme o que você sabe do produto.
4. Re-verificar: cada critério de pronto vira um teste antes de começar.

**Vira skill.** `verification-loop`, seção "definir o pronto".

**Vira check automático.** Nada. Critério de pronto que não é executável não serve.

**Humano decide.** Escopo, prioridade, produto. Sempre.

### 4.9 Aprovar irreversível, custo e credencial

**Hoje.** Aprovar deploy, force-push, apagar dado, gastar, mandar mensagem externa.

**Fluxo.**

1. Executar: o agente para antes da ação irreversível e escreve a pergunta.
2. Verificar: o gate confirma que a ação está na allowlist e dentro do orçamento.
3. Corrigir: se não está, o agente volta e faz o reversível.
4. Re-verificar: o log registra quem aprovou o quê.

**Vira skill.** `human-gates`.

**Vira check automático.** `pre_tool_call` com `fail_closed`, orçamento de tokens e tempo, allowlist de domínio.

**Humano decide.** Sempre. Por desenho.

## 5. O que este repo entrega

| Artefato | Etapa | Tipo |
| --- | --- | --- |
| `skills/bottleneck-audit` + `scripts/audit_sessions.py` | descobre a sua ordem | skill + script |
| `skills/verification-loop` | 4.1 | skill |
| `skills/create-verification-skill` (pstack) | 4.1 | skill emprestada |
| `skills/maintain-verification-skill` (pstack) | 4.5 | skill emprestada |
| `skills/no-comments` (pstack) | 4.4 | skill emprestada |
| `skills/constraint-compiler` | 4.4 | skill |
| `skills/skill-eval` | 4.6 | skill |
| `skills/overnight-handoff` | 4.1 a 4.4 rodando sem você | skill + scripts |
| `skills/human-gates` | 4.9 | skill |
| `prompts/*.md` | 4.1, 4.2, 4.6, 4.7 | prompt |
| `hooks/guard.py` + `.agent-guard.json` | 4.4 | hook Hermes e pre-commit |

## 6. O que eu já sei do seu histórico

Rodei o `audit_sessions.py` no perfil `assistente_vinicius` (1.288 sessões, 1.903 mensagens suas, de 5 de novembro a 26 de dezembro de 2026):

- 221 respostas finais do assistente oferecem uma próxima ação em vez de concluir (12% das 1.793 respostas finais). É o custo de "quer que eu faça X?".
- 17 chamadas ao `clarify`, cada uma uma pausa da fila.
- 1.102 mensagens suas (58%) contêm marca de correção ("não", "errado", "refaz", "de novo"). O número é grosseiro porque qualquer "não" conta.

Isso não é um veredito sobre o seu uso. É o insumo que o script entrega para você ranquear com dados. A versão que está no repo aceita `--db` e escreve um TSV por sessão e um resumo em markdown.

## 7. Ordem de adoção

Semana 1: rode `bottleneck-audit` no seu histórico e instale o `hooks/guard.py` com uma regra só (aquele comentário que você mais repete).

Semana 2: construa o `create-verification-skill` do seu projeto principal. É o item 1 do ranking.

Semana 3: transforme em check duro os três comentários de revisão mais repetidos e ligue o `maintain-verification-skill` no PR.

Semana 4: com a verificação confiável, comece a soltar tarefas no `overnight-handoff`.

## 8. O que ainda não está resolvido

- O ganho de cada etapa é uma estimativa. O script só mede os sinais do histórico do Hermes, não do Cursor nem do Claude Code.
- A promoção a auto-merge exige uma política de risco escrita, que é específica do seu repositório.
- O vídeo não trata de custo de eval; o limite de tokens é o seu.
