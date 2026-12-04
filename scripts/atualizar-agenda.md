# Atualizar o dashboard Agenda

Dashboard: {{URL_DASHBOARD}} (tipo Dashboard, datasets `tarefas` e `marcos`, ambos arquivos JSON anexados). Como foi criado e o formato dos dados: `docs/dashboard.md`.
Roda pela rotina `atualizar-agenda` (prompt em `scripts/tarefa-agendada-agenda.md`) e deve ser rodado também ao fim de qualquer sessão que mude tarefas ou `marcos:` no vault (`/fechar` passo 4).

> [!warning] O conector de artefatos só anexa arquivos de pastas liberadas para a sessão: a pasta temporária do sistema e o scratchpad são recusados. Por isso os JSON são gerados em `.agenda-tmp/` dentro do vault (ignorada pelo git) e apagados no fim.

Ferramentas: conector de artefatos (`mcp__claude-artifacts__*`: `db_list`, `upload_asset`, `db_write`, `delete_asset`). Em versões antigas do app eram `Artifact`/`ArtifactData`, com a mesma sequência. O `slug` (UUID) não é o id da URL: `get_artifact` com a URL devolve o slug; anotar aqui na primeira vez (`slug: ...`).

1. Na raiz do vault: `git pull` (se houver remoto).
2. Gerar os dados: `mkdir -p .agenda-tmp && python -I -X utf8 scripts/agenda_json.py .agenda-tmp/agenda.json .agenda-tmp/marcos.json`.
3. Ler os datasets atuais: `db_list` com o `slug` do dashboard e `collection: "datasets"`. Guardar `version` e o `source.url` antigo de `tarefas` e `marcos`.
4. Enviar os dois arquivos numa chamada: `upload_asset` com o `slug` e `files: [{name: "agenda.json", path: "<vault>/.agenda-tmp/agenda.json"}, {name: "marcos.json", path: "<vault>/.agenda-tmp/marcos.json"}]` (caminho absoluto completo, sem `~` nem nome curto do Windows). A resposta dá a `url` (`/_blob/<id>`) de cada um.
5. `db_write` com dois `update` (paths `datasets/tarefas` e `datasets/marcos`), cada um com o `ifVersion` lido no passo 3 e `data`:
   `{"source": {"format": "json", "kind": "file", "url": "<nova url>", "name": "agenda.json" | "marcos.json"}, "updated": {"at": "<agora UTC ISO>", "by": "Claude (scripts/agenda_json.py)"}, "edit": {"via": "claude", "at": "<agora UTC ISO>"}}`
   Conflito de versão: ler de novo e refazer.
6. Só depois do passo 5 dar certo: apagar os assets antigos com `delete_asset` (`slug`, `id` = os 32 caracteres depois de `/_blob/` da url antiga). Nunca apagar um id que algum dataset ainda use.
7. Apagar os JSON de `.agenda-tmp/`. Não mexer em `index.html` nem em outros documentos do painel. Não fazer commit (o passo não muda o vault).
