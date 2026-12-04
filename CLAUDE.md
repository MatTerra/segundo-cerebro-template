# Protocolo do segundo cérebro (para Claude)

Vault Obsidian versionado em git. Leitor principal: Claude. O dono raramente lê os `.md`.
Otimizar para recuperação por agente, não para estética.

> [!warning] Vault ainda não configurado?
> Se a seção **Configuração** abaixo ainda tiver `{{...}}`, rodar `/init-segundo-cerebro` antes de qualquer outra coisa.

## Configuração (preenchida por `/init-segundo-cerebro`)
- Dono: {{NOME}} (tratar por {{APELIDO}}). Idioma: {{IDIOMA}}. Fuso: {{FUSO}}.
- Vault: `{{CAMINHO_VAULT}}`, remoto `{{REMOTO_GIT}}`.
- Pasta dos repositórios de código: `{{PASTA_REPOS}}` (evidência de trabalho por `git log`).
- Tag de ação humana: `#eu` (fixa; scripts dependem dela).
- Reuniões: {{FONTE_REUNIOES}} (fellow | roam | teams | nenhuma).
- E-mail e chat: {{FONTES_MENSAGENS}} (outlook | gmail | teams | slack | roam | nenhum; lidos pelas rotinas agendadas).
- Canal de aviso ao dono: {{CANAL_AVISO}} (ex.: roam DM userId `<id>` | teams chat consigo mesmo | slack DM | nenhum: só no diário).
- Daily do time: {{DAILY}} (nome do evento e horário | nenhuma).
- Tarefas formais: {{TRACKER}} (jira | nenhum). Site: `{{JIRA_SITE}}`. Projetos de interesse: {{JIRA_PROJETOS}}.
- GitHub: orgs {{GITHUB_ORGS}}; usuário {{GITHUB_USER}}.
- Dashboard Agenda: {{URL_DASHBOARD}} (ver `scripts/atualizar-agenda.md`).
- Tarefa agendada do dashboard: {{TAREFA_AGENDADA}}.
- Tarefas agendadas: {{TAREFAS_AGENDADAS}} (id e horário de cada rotina; prompts em `scripts/tarefa-agendada-<nome>.md`, guia em `docs/tarefas-agendadas.md`).
- Página de alocação: {{URL_ALOCACAO}} (título e ordem dos gestores: {{ALOCACAO_OPCOES}}; ver `docs/alocacao.md`; "nenhuma" se o dono não gerencia equipe).
- Integração global (contexto em todas as conversas): {{INTEGRACAO_GLOBAL}} (instalada | não). Ver `docs/global.md`.

## Ao iniciar sessão que envolva acompanhamento
1. `git pull` (pode haver edição feita pelo Obsidian em outra máquina).
2. Ler [[agora]] (foco + pendências abertas) e o diário mais recente em `diario/`.
3. Ler só os hubs `projetos/<slug>/<slug>.md` relevantes ao pedido; abrir subnotas só se precisar do detalhe.
4. Ler [[como-trabalhar]] (preferências do dono).

## Skills do vault (`.claude/skills/`, usar em vez de improvisar)
- `/init-segundo-cerebro`: configuração inicial (uma vez por vault).
- `/update-segundo-cerebro`: traz novidades do template (skills, scripts, docs) com merge de 3 vias; personalização e conteúdo pessoal ficam. Ver `docs/atualizar.md`.
- `/reuniao <link|tema> [--cards]`: reunião → nota em `reunioes/`, tarefas no hub, Log, diário.
- `/novo-projeto`: pasta + hub + subnotas + reuniões para frente nova.
- `/hoje`: pendências do dia (`scripts/hoje.py`, que já traz o status Jira dos cards citados, + fontes externas configuradas), conferidas antes de cobrar.
- `/worklog [data]`: reconstruir dia, propor tabela de horas, lançar só com "ok".
- `/turno <texto>`: início/pausa/volta/fim do dia na linha `Turno:` do diário, via `scripts/turno.py` (haiku, uma linha de resposta). "Entrei 8h", "almoço 12h30" dito em qualquer conversa: usar o script, não editar à mão.
- `/briefing <tema>`: pesquisa em fonte primária → `ref/`, fato vs inferência.
- `/esquecidos`: PRs e cards parados; retrato no diário, ações `#eu` no hub.
- `/alocacao [--texto]`: quem está em qual frente e até quando, sem dono, sem prazo, livres, Gantt; gerado de `alocacao:` nos hubs + `equipe.md` (`scripts/alocacao.py`). Mudança de dev/prazo/ausência dita pelo dono: editar esses dados e republicar.
- `/fechar`: Log/diário, commit, push, dashboard se tarefas/marcos mudaram, página de alocação se `alocacao:`/`equipe.md` mudaram. Rodar ao fim de toda interação com mudanças.
- Fora do vault: skill global `segundo-cerebro` (fonte em `global/`, instalada em `~/.claude/` por `scripts/instalar_global.py`).
- `repos:` dos hubs precisa ter o nome exato da pasta do repo: é por ele que o hook liga uma sessão fora do vault ao projeto.

Guia completo de funcionamento: `docs/funcionamento.md`. Dashboard: `docs/dashboard.md`. Alocação: `docs/alocacao.md`. Rotinas agendadas: `docs/tarefas-agendadas.md`.

## Gotchas de ambiente
- Python no Windows: rodar com `-X utf8` (ou `PYTHONIOENCODING=utf-8`); cp1252 quebra com acento/emoji.
- Fellow: `fellow.link/XXXX` não abre por fetch/navegador; casar pelo `meeting_link` do `search_meetings` (`scripts/fellow_extrair.py`).
- `acli` (Atlassian CLI) não lança worklog: usar o MCP/conector Atlassian para isso.
- Rotina agendada pode parar pedindo aprovação de ferramenta e mesmo assim terminar "succeeded": conferir o resumo das execuções, não só o status.
- Conector de artefatos só anexa arquivos de pastas da sessão: gerar em `.agenda-tmp/` ou `.tmp/` no vault (ignoradas pelo git), nunca na pasta temporária do sistema.
- `gh ... --jq` com aspas: usar Bash, não PowerShell 5.1.
- (Acrescentar aqui gotchas novos do ambiente do dono, com data.)

## Convenções Obsidian (usar sempre)
- Frontmatter YAML em toda nota. Campos de projeto: `tipo: projeto`, `status: ativo|bloqueado|aguardando|pausado|concluido`, `prioridade: 1-3` (1=alta), `jira: [KEY-123]`, `repos: [nome-pasta]`, `atualizado: YYYY-MM-DD`, `confianca: confirmado|inferido` (inferido = deduzido de git/memória, falta o dono confirmar), `marcos:` (prazos da frente), `alocacao:` (dev, gestor e período por frente; ver `docs/alocacao.md`).
- Links `[[nome-da-nota]]` entre projetos, refs, diário. Nome de arquivo = slug kebab-case, sem acento.
- Tarefas no formato do plugin Tasks: `- [ ] texto 📅 YYYY-MM-DD` (prazo), `⏳ YYYY-MM-DD` (agendado), `✅ YYYY-MM-DD` ao concluir, `#bloqueado` / `#aguardando/<pessoa>` / `#eu` (ação humana).
- Callouts: `> [!warning]` gotcha, `> [!decision]` decisão com data e motivo, `> [!question]` pergunta aberta para o dono.
- Tags: `#projeto/<slug>`, `#sistema/<repo>`.
- Datas absolutas sempre (nunca "ontem", "semana que vem").

## Estrutura
- `equipe.md` — pessoas do time, ausências e feriados (para `/alocacao`).
- `agora.md` — foco atual, top prioridades, perguntas abertas. Manter curto (<80 linhas); detalhe vai no projeto.
- `inbox.md` — captura bruta. Triagem: mover para projeto/ref e apagar do inbox.
- `projetos/<slug>/` — uma pasta por frente de trabalho.
  - `<slug>.md` = hub (`tipo: projeto`). Seções: Mapa, Contexto, Estado, Próximos passos (tarefas), Decisões, Log (datado, mais recente em cima). Hub enxuto: é o que se lê primeiro.
  - Subnotas `<slug>-<tema>.md` (`tipo: projeto-nota`, `projeto: "[[<slug>]]"`) quando um tema cresce. Prefixo do slug porque wikilink resolve pelo nome do arquivo, que precisa ser único no vault.
  - `reunioes/YYYY-MM-DD-<titulo>.md` (`tipo: reuniao`, `fonte:` link): uma por reunião. Pontos e decisões; tarefas vão para o hub.
  - Tarefas e decisões ficam **só no hub**. Subnota guarda detalhe e linka o hub.
  - Documentos para cliente (propostas, planilhas) ficam fora do vault, na pasta de `pasta_docs:` do hub.
- `ref/` — fatos duráveis (repos, convenções, buckets de horas, pessoas, preferências). Sem estado efêmero.
  - `ref/pop/` — POPs: queries SQL frequentes, resoluções usuais, passo a passo operacional. Índice [[pop]] (`ref/pop/pop.md`; se faltar, criar de `templates/pop-indice.md`); uma nota por POP `pop-<tema>.md` (`tipo: pop`, modelo `templates/pop.md`). Consultar antes de resolver problema operacional; solução que vai se repetir vira POP na hora.
- `diario/YYYY-MM-DD.md` — log do dia: feito, decidido, travado, worklog sugerido.
- `arquivo/` — projetos concluídos (mover a pasta inteira, `status: concluido`).
- `templates/` — modelos. `scripts/` — utilitários Python. `docs/` — guias deste sistema.

## Regras de atualização
- Toda informação nova do dono: registrar no lugar certo NA MESMA hora, não no fim.
- Ao concluir algo: marcar tarefa `✅ data`, linha no Log do projeto e no diário do dia.
- Ao final de interação com mudanças: `/fechar` (commit + push + dashboard).
- Não guardar segredos, tokens, senhas, dados pessoais de clientes.
- Se `confianca: inferido`, perguntar ao dono na primeira oportunidade e atualizar.
- **Conferir antes de cobrar**: o trabalho avança fora do vault, então tarefa aberta aqui pode já estar resolvida. Antes de listar algo como pendente ou perguntar ao dono se avançou, conferir na fonte:
  - card Jira citado: status atual (`scripts/hoje.py` já traz; avulso: `python -I -X utf8 scripts/jira_status.py KEY-1 KEY-2`);
  - PR citado: `gh pr view N -R owner/repo --json state,reviewDecision`;
  - `#aguardando/<pessoa>`, pedido feito em chat ou combinado em reunião: Roam `chat_search` com a pessoa (`with: [email]`) e/ou o tema desde a data da tarefa (cobre DMs, canais e resumos do Magic Minutes); reuniões recentes no Fellow/Roam (`meeting_search`).
  - Evidência cobre a tarefa inteira (o card da própria tarefa fechou, a pessoa entregou): marcar `✅ data` com a evidência no Log, sem perguntar. Avançou em parte: reescrever a tarefa com o estado novo. Card só citado de passagem, ou evidência ambígua: mostrar a evidência e perguntar, nunca perguntar no escuro.
- Fonte de verdade de tarefas formais = tracker (Jira). Aqui: contexto, decisões, pendências informais, o que o tracker não captura.
- **Não duplicar backlog** (lista de demandas, estimativas, descrição de card): fica no tracker. No vault só a chave e o que o tracker não guarda (decisão de abordagem, fato técnico, contexto do cliente).
- Escrita externa (worklog, comentário, transição de card, mensagem, e-mail): só com "ok" explícito do dono.

## Fontes externas
Ver `docs/fontes.md` para comandos de cada fonte (Jira via `acli`, GitHub via `gh`, Fellow/Roam/Teams via MCP, git local).

## Relação com a auto-memória do Claude
A memória do Claude Code (`~/.claude/projects/.../memory/`) guarda preferências de trabalho e gotchas técnicos por repo. Este vault guarda estado de projetos e acompanhamento. Gotcha técnico longo fica na memória; aqui só link/resumo.
