# Rotina: atualizar o dashboard Agenda

Prompt da rotina `atualizar-agenda` (sugestão: `30 7,13 * * 1-5`). A tarefa agendada só aponta para este arquivo (ver `docs/tarefas-agendadas.md`). Os outros prompts de rotina ficam em `scripts/tarefa-agendada-<nome>.md`.

---

Atualize os dados do dashboard Agenda (URL na linha "Dashboard Agenda" da Configuração do `CLAUDE.md`) a partir do vault.

Siga exatamente o procedimento de `scripts/atualizar-agenda.md`: `git pull`; gerar os JSON em `.agenda-tmp/` dentro do vault (ignorada pelo git; o conector de artefatos recusa arquivos fora das pastas da sessão, inclusive a pasta temporária do sistema); enviar os dois como assets do dashboard com caminho absoluto; atualizar os datasets `tarefas` e `marcos` com controle de versão; só então apagar os assets antigos; apagar os JSON.

Regras:
- Não altere a página (index.html) nem outros documentos do dashboard.
- Não faça commit nem edite notas do vault.
- Se o `git pull` falhar ou o script der erro, pare e diga o erro no resumo, sem tocar no dashboard.
- Resumo final em uma linha: quantas tarefas e marcos foram enviados, ou o erro. Se o envio foi recusado ou pediu aprovação, diga isso com todas as letras (a rodada termina "succeeded" mesmo sem atualizar nada).

> [!warning] A primeira execução costuma parar pedindo aprovação para as ferramentas de artefato. Rodar uma vez com o dono por perto e aprovar; depois conferir pelo resumo das execuções se o painel está de fato atualizando.
