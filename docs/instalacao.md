# Instalação

## Pré-requisito: hardmode

Criar e manter a skill de verificação do app mora no `hardmode`, do [vstack](https://github.com/viniciuscsouza/vstack). Escolha um dos dois:

```bash
# A) usar o vstack como MCP (stdio)
uv tool install "git+https://github.com/viniciuscsouza/vstack@8b6a2ddf559fa7284447181259883179b786b749"  # ancora em SHA: ainda nao ha tag
hermes -p dev mcp add vstack --command v-mcp
hermes -p dev mcp test vstack

# B) já ter o hardmode entre as skills do perfil
hermes -p dev skills list | grep hardmode
```

No perfil `dev` desta máquina o hardmode já está instalado (veio do `dev-byom`). O vstack como MCP serve as 10 skills dele por `list_skills`/`read_skill`; o host precisa de ferramentas MCP para usar.

## Skills

**Projeto (qualquer agente que leia skills de diretório):**

```bash
mkdir -p .agents/skills
cp -r skills/* .agents/skills/
```

O Cursor lê `.cursor/skills/`, o Claude Code lê `.claude/skills/`, o Codex lê `.agents/skills/`. Escolha a pasta do seu harness (um `cp -r` para cada uma que você usa).

**Hermes (perfil):**

```bash
mkdir -p "$HERMES_HOME/skills/out-of-the-loop"
cp -r skills/* "$HERMES_HOME/skills/out-of-the-loop/"
hermes skills list | grep -E "verification-loop|constraint-compiler|skill-eval|overnight-handoff|human-gates|bottleneck-audit"
```

## Hook de guarda no Hermes

O hook `hooks/guard.py` responde no protocolo de `pre_tool_call`: recebe o JSON em stdin, devolve `{"action":"block"}` e sai com código 2 quando o texto viola uma regra. Copie o exemplo de regras para a raiz do projeto:

```bash
cp hooks/.agent-guard.example.json .agent-guard.json
```

Registre o hook no `config.yaml` do perfil (via `hermes config set`, não editando o arquivo à mão):

```bash
hermes config set hooks.pre_tool_call '[{"matcher":"write_file|patch","command":"python3 /caminho/absoluto/out-of-the-loop/hooks/guard.py","timeout":10,"fail_closed":true}]'
hermes hooks doctor
```

Na primeira vez que o Hermes rodar o hook, ele pergunta se você aceita o comando (allowlist por evento e comando). `fail_closed: true` garante que um hook quebrado bloqueie a escrita em vez de liberar.

Para testar sem esperar uma sessão:

```bash
bash hooks/test_guard.sh
echo '{"tool_name":"write_file","tool_input":{"path":"a.tsx","content":"useEffect()"},"cwd":"."}' | python3 hooks/guard.py; echo $?
```

## Hook de guarda no git

```bash
git config core.hooksPath /caminho/absoluto/out-of-the-loop/hooks
```

Ou copie `hooks/pre-commit` para `.git/hooks/pre-commit`. O hook lê `.agent-guard.json` na raiz do repositório. Sem o arquivo, não faz nada.

## Script de auditoria

```bash
python3 skills/bottleneck-audit/scripts/audit_sessions.py --db ~/.hermes/state.db --out audit/
```

Só leitura. Ele escreve `audit/audit_summary.md` e `audit/audit_sessions.tsv`.

## Handoff noturno

Nada a instalar. Copie `skills/overnight-handoff/scripts/*.sh` para o worker e para a sua máquina. Teste local:

```bash
bash skills/overnight-handoff/scripts/make_bundle.sh <repo> <saida>
```

## Segurança

Hook roda com as suas credenciais, igual a uma entrada de cron. Leia o `guard.py` antes de instalar, mantenha o caminho curto e rode `hermes hooks doctor` depois de mudar a configuração.
