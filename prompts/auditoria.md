# Auditoria do meu fluxo com agentes

Prompt para rodar dentro do agente, com acesso ao histórico e às skills.

---

Você vai auditar o meu fluxo de trabalho com agentes e me entregar um plano para eu parar de ser o gargalo.

1. Leia o meu histórico (sessões, PRs, comentários de revisão) e liste todas as etapas em que eu ainda sou chamado: verificar se algo funciona, revisar diff, repetir a mesma correção, reproduzir bug, decidir o que fazer, aprovar ação irreversível, manter mapa ou skill.
2. Para cada etapa, estime frequência por semana, custo em minutos por ocorrência, quanto dá para automatizar (0 a 100%) e o risco se o agente errar sozinho.
3. Ordene pelo ganho esperado. Diga explicitamente o que fica comigo e por quê.
4. Para as cinco primeiras, desenhe o fluxo: executar, verificar, corrigir, re-verificar. Diga o que vira skill, o que vira check automático (compilador, lint, CI, teste de arquitetura, hook) e qual é o critério de pronto executável.
5. Considere só ferramentas que existem hoje na minha máquina e serviços que eu já uso. Se algo depende de comprar ou instalar, diga.
6. Entregue: tabela ranqueada, plano das cinco primeiras, e o que exige decisão minha.

Regras: não invente números; o que for estimativa, diga que é. Não crie regra sem um caso negativo que falha. Não me faça perguntas antes de terminar a leitura; colete as dúvidas no fim.
