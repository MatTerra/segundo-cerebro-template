# Rotina: PRs e cards esquecidos (semanal)

Prompt da rotina `esquecidos-semanal` (sugestão: `0 8 * * 1`). A tarefa agendada só aponta para este arquivo (ver `docs/tarefas-agendadas.md`).

---

Trabalhe no vault (leia o `CLAUDE.md` primeiro e siga as convenções e o `ref/como-trabalhar.md`).

1. `git pull --rebase --autostash -q` no vault.
2. Execute a skill `/esquecidos` (`.claude/skills/esquecidos/SKILL.md`) com as orgs, repos e projetos da Configuração do `CLAUDE.md`. Se o `acli` não estiver autenticado, use o conector Atlassian (`searchJiraIssuesUsingJql`).
3. Compare com o último diário que tenha a seção "PRs/issues esquecidos" e destaque o que continua parado e o que foi resolvido.
4. Registre a seção "## PRs/issues esquecidos (varredura YYYY-MM-DD)" no `diario/YYYY-MM-DD.md` de hoje (crie de `templates/diario.md` se não existir). Ações do dono viram tarefas `#eu` no hub do projeto certo; marque ✅ as que já se resolveram. Itens numerados.
5. `git add` só do diário e dos hubs que esta rodada mudou (nunca `git add -A`), commit "Varredura semanal de PRs/issues esquecidos", `git pull --rebase --autostash -q`, `git push`.

Somente leitura no GitHub e no tracker: nunca comentar, aprovar, mergear, fechar PR nem transicionar card. Termine com um resumo de até 10 linhas numeradas dos itens mais críticos.
