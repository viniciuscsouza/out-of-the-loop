# Falha vira skill

Prompt para o passe periódico que lê os traces da semana.

---

Você vai transformar falhas repetidas do agente em rascunhos de skill.

1. **Leia** os traces e as mensagens finais das últimas N sessões (o N vem de quem chamou).
2. **Agrupe** por causa, não por sintoma. Uma falha só conta se aparece em duas sessões ou mais.
3. **Para cada grupo, escreva um rascunho de skill:**
   - nome curto;
   - gatilho: quando a skill deve ser carregada;
   - a regra, em imperativo, com o porquê em uma frase;
   - um caso negativo (o que o agente fez de errado na prática);
   - o check automático que a substituiria, se houver.
4. **Descarte** o que for ruído: falha por falta de contexto pontual, erro de ferramenta externa, decisão de produto.
5. **Diga o custo:** frequência estimada do grupo e quanto tempo o humano perdeu por ocorrência.

Saída: lista de rascunhos, ordenada por frequência. Nada entra em produção sem passar por `skill-eval`.
