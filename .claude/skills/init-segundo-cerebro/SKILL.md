---
name: init-segundo-cerebro
description: Configura um segundo cérebro novo a partir deste template - coleta dados do dono e das fontes (reuniões, Jira, GitHub, repos), preenche a Configuração do CLAUDE.md, cria as notas iniciais, o repositório git, o dashboard Agenda, as rotinas agendadas recomendadas (sincronização do vault, prazos, esquecidos, dashboard; daily e worklog opcionais) e a integração global (contexto do vault em todas as conversas do Claude Code). Use na primeira sessão do vault, ou quando o dono disser "configura o segundo cérebro", "init", "começar do zero".
argument-hint: "[--refazer]"
---

# /init-segundo-cerebro

Roda uma vez por vault. Idempotente: se um passo já está feito, conferir e seguir.
Escrita externa (repo remoto, dashboard, rotinas agendadas) só com "ok" explícito do dono.

## 0. Já configurado?
- `grep -c "{{" CLAUDE.md`. Zero e sem `--refazer`: dizer que já está configurado, mostrar a seção Configuração e perguntar o que mudar. Parar.

## 1. Pré-requisitos (conferir, não instalar sem ok)
Rodar em paralelo e montar uma tabela ok/falta:
- `git --version`, `python --version` (ou `py`), `gh auth status`, `acli --version` (Windows: `$LOCALAPPDATA/Microsoft/WinGet/Links/acli.exe`).
- MCPs disponíveis na sessão (ToolSearch): Fellow (`search_meetings`), Roam (`meeting_list`), Microsoft 365/Teams, Atlassian (`addWorklogToJiraIssue`), artefatos, scheduled-tasks (`create_scheduled_task`; só no app desktop).
- Faltou algo: explicar o que perde (ex.: sem `acli` → `/esquecidos` e `/worklog` sem Jira) e como instalar. Não bloquear: o vault funciona só com git + Python.

## 2. Coletar (uma mensagem só; AskUserQuestion para escolhas fechadas)
- Nome e como quer ser chamado; idioma das respostas; fuso.
- Pasta onde ficam os repositórios de código (ex.: `C:\Projetos`, `~/code`).
- Fonte de reuniões: Fellow, Roam, Teams, nenhuma.
- E-mail e chat que as rotinas podem ler: Outlook, Gmail, Teams, Slack, Roam, nenhum (só os que têm conector na sessão).
- Canal de aviso: onde as rotinas mandam mensagem ao próprio dono (DM no Roam ou Slack, chat consigo mesmo no Teams) ou nenhum (fica só no diário). Guardar o id do dono no canal (ex.: `get_me`), nunca token.
- Participa de daily? Nome do evento na agenda e horário (para `assistente-daily`).
- Tracker: Jira (site `xxx.atlassian.net` + chaves de projeto de interesse) ou nenhum. Usa cards "balde" para lançar horas sem card próprio? Quais e com que regras?
- GitHub: orgs e usuário a acompanhar em `/esquecidos`; filtro de time (prefixos de título, repos, autores) se a org for grande.
- Repositório remoto do vault: criar privado no GitHub (`gh repo create <nome> --private --source . --push`, só com ok) ou outro remoto, ou só local.
- Preferências de trabalho (respostas curtas? o que nunca fazer?) → [[como-trabalhar]].
- Frentes de trabalho atuais (nome, cliente, chave Jira, repo, prazo) — viram projetos no passo 5.
- Gerencia equipe? Se sim: pessoas do time, gestores (ordem das colunas) e quem está em cada frente até quando → `equipe.md` e `alocacao:` (passo 6b).

## 3. Preencher
- `CLAUDE.md` > Configuração: trocar cada `{{...}}`. Fonte/tracker ausente: escrever `nenhum` e, nas skills que dependem dele, a skill já pula a etapa.
- `ref/como-trabalhar.md`: preferências, com data.
- `ref/buckets-worklog.md`: cards balde e regras (se houver Jira).
- `ref/pessoas.md`, `ref/repos-e-sistemas.md`: o que já veio na coleta.
- `agora.md`, `inbox.md`: `atualizado:` = hoje.
- `diario/<hoje>.md` de `templates/diario.md` com "Vault configurado" em Feito.
- Apagar o callout "Vault ainda não configurado?" do topo do `CLAUDE.md`.
- `README.md` é do template: substituir por 3 linhas ("Segundo cérebro de <nome>. Ver CLAUDE.md.").

## 4. Git
- **Antes de mexer no git**, ligar o vault ao template para receber atualizações (`/update-segundo-cerebro`):
  - veio de `git clone`: `python -I -X utf8 scripts/atualizar_template.py --iniciar "$(git remote get-url origin)" --base HEAD`;
  - veio de download/cópia sem git: `--iniciar <url do template>` (base = template atual).
  Isso grava `.segundo-cerebro/template.json` e o remoto `template`. Depois: `git remote remove origin` (opcionalmente `rm -rf .git && git init`; o vínculo continua valendo, o remoto `template` é recriado sozinho).
- `git init` se preciso; branch `main`; commit inicial "Vault configurado".
- Remoto conforme o passo 2 (só com ok). Confirmar que é **privado**: `gh repo view --json visibility`.

## 5. Projetos iniciais
Para cada frente citada: `/novo-projeto` (pode ser em lote, pedindo só o que faltar). Frente sem detalhe: hub mínimo com `confianca: inferido` e `> [!question]`.
Opcional, com ok: varrer `git log --since=60.days` dos repos da pasta configurada para sugerir frentes esquecidas (vai para `inbox.md`, não vira projeto sozinho).

## 6. Dashboard Agenda (opcional, com ok)
Seguir `docs/dashboard.md` > Criar. Gravar a URL na Configuração do `CLAUDE.md` e no topo de `scripts/atualizar-agenda.md`.

## 6b. Alocação da equipe (opcional, se gerencia equipe)
`equipe.md` de `templates/equipe.md` com as pessoas; `alocacao:` nos hubs criados no passo 5; depois `/alocacao` (publica e grava a URL em Configuração). Não gerencia: `Página de alocação: nenhuma`.

## 7. Rotinas agendadas (recomendado, com ok)
Catálogo, prompt-ponteiro e regras: `docs/tarefas-agendadas.md` > Criar. Sem o tool `create_scheduled_task` (fora do app desktop): pular, escrever `nenhuma` na Configuração e listar como `#eu` no inbox.
1. Montar a proposta a partir da coleta, com horários ajustados ao expediente e fuso do dono:
   - **recomendadas**: `sincronizar-segundo-cerebro` (se há fonte de reuniões, e-mail, chat ou tracker), `atualizar-agenda` (se o passo 6 criou o dashboard), `esquecidos-semanal` (se há GitHub ou Jira), `prazos-e-urgencias` (se há canal de aviso);
   - **opcionais**: `assistente-daily` (se há daily; 1 hora antes dela), `worklog-diario` (se lança horas no Jira).
2. AskUserQuestion com `multiSelect`: as recomendadas primeiro, cada uma com horário e o que escreve. Avisar que rodam com o app aberto e o computador acordado, e que cada rodada consome uso.
3. Criar as escolhidas com o prompt-ponteiro (caminho do vault e `taskId` preenchidos; `title` no idioma do dono; sem `model`).
4. Rodar cada uma uma vez agora (`run_scheduled_task`) e pedir ao dono que abra a execução e aprove as ferramentas pedidas. Conferir o resumo de cada execução (`list_task_runs`): "succeeded" sem ter feito o trabalho é falha.
5. Gravar em Configuração: "Tarefas agendadas" (id e horário de cada uma) e "Tarefa agendada do dashboard". Tarefa `#eu` no inbox para conferir as execuções no dia seguinte.

## 8. Contexto em todas as conversas (recomendado, com ok)
Liga o vault às sessões do Claude Code fora dele (qualquer repo, qualquer pasta). Explicar as três peças e pedir ok:
- bloco no `~/.claude/CLAUDE.md` (sempre carregado; diz onde está o vault e quando consultar/registrar);
- skill global `~/.claude/skills/segundo-cerebro/` (consultar e registrar de fora do vault);
- hook `SessionStart` em `~/.claude/settings.json` que roda `scripts/contexto_sessao.py` e injeta o resumo do hub cujo `repos:` contém a pasta atual (ou o Foco do `agora.md`).
Rodar `python -I -X utf8 scripts/instalar_global.py --dry-run`, mostrar a saída, e só então sem `--dry-run`. Idempotente; faz `.bak` de `CLAUDE.md` e `settings.json`; `--remover` desfaz.
Testar: `python -I -X utf8 scripts/contexto_sessao.py --cwd <um repo ligado a um hub>`.
Mudou a pasta do vault: rodar o instalador de novo.

## 9. Obsidian (ação humana, listar no fim)
- Abrir a pasta como vault no Obsidian.
- Instalar plugins da comunidade **Tasks** e **Dataview** (as consultas do `agora.md` usam Tasks).
- Opcional: plugin Obsidian Git para sincronizar quando editar fora do Claude.
Registrar como tarefas `#eu` em `inbox.md` o que ficar pendente.

## 10. Fechar
`/fechar`. Resumo final: o que foi configurado (com as rotinas e seus horários), o que ficou pendente (`#eu`), e os 3 comandos para começar: `/hoje`, `/reuniao <link>`, `/novo-projeto` (e `/turno` para registrar horários do dia).
