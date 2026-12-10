---
name: update-segundo-cerebro
description: Traz para este vault (cópia pessoal) as novidades do template do segundo cérebro - skills, scripts, docs, integração global, modelos - com merge de 3 vias que preserva a personalização local. Use para "/update-segundo-cerebro", "atualiza o segundo cérebro", "tem novidade no template?", "puxa as melhorias do template".
argument-hint: "[--status]"
---

# /update-segundo-cerebro

Script: `scripts/atualizar_template.py` (docstring com detalhes). Conteúdo pessoal (`projetos/`, `diario/`, `arquivo/`, `ref/`, `agora.md`, `inbox.md`, `README.md`) nunca é tocado.

## 1. Vínculo
- Sem `.segundo-cerebro/template.json`: vault ainda não ligado ao template.
  - Perguntar a URL do template (padrão: a que o dono usou para copiar; ver `git remote -v` e o README do template).
  - Perguntar se o vault está em dia com o template. Sim: `--iniciar <url>`. Não: achar o commit do template de onde ele saiu (`git log template/main` pela data da cópia) e usar `--iniciar <url> --base <sha>`. Na dúvida, usar o primeiro commit do template e esperar mais conflitos.
  - Commitar `.segundo-cerebro/template.json`.

## 2. Ver o que mudou
`python -I -X utf8 scripts/atualizar_template.py --status`
Resumir ao dono: commits novos do template (o que cada um traz) e arquivos `[editado aqui]`, que podem dar conflito. Em dia: dizer e parar. Com `--status` no pedido: parar aqui.

## 3. Aplicar (só com ok do dono)
1. Árvore limpa (senão `/fechar` antes).
2. `python -I -X utf8 scripts/atualizar_template.py --aplicar`.
3. **Conflitos** (`<<<<<<< este vault` / `=======` / `>>>>>>> template`): resolver arquivo a arquivo. Regra: manter a personalização do dono (nomes, tags, escopo, caminhos, URLs, regras próprias) e adotar o comportamento novo do template. Na dúvida, mostrar os dois lados e perguntar. Depois `git add <arquivo>`.
4. **Falhas** (removido no template mas editado aqui, binário): mostrar e perguntar.
5. Avisos do script:
   - `global/` mudou: `python -I -X utf8 scripts/instalar_global.py` (com ok; mostra `--dry-run` antes).
   - `CLAUDE.md` com `{{...}}`: campo novo na Configuração; perguntar o valor e preencher.
   - Skills novas ou mudadas: valem em sessão nova.
6. Conferir: `grep -rn "<<<<<<<\|>>>>>>>" . --include=*.md --include=*.py` vazio; `python -m py_compile scripts/*.py`.
7. Commit `template: atualizado até <sha curto>` + push. Linha no diário do dia (Feito) com o que entrou.
8. Passo 4 (tarefas agendadas).

## 4. Tarefas agendadas
Uma tarefa agendada do app desktop guarda o prompt no próprio `~/.claude/scheduled-tasks/<taskId>/SKILL.md`. Prompt escrito por extenso (inline) não recebe as correções do template: a rodada segue o texto velho e pode terminar "succeeded" sem ter feito nada (caso real: upload ao dashboard recusado porque o prompt mandava gerar os JSON fora do vault). Prompt-ponteiro, que só manda ler um arquivo do vault, recebe tudo pelo merge. Rodar depois de aplicar, e sempre que o dono pedir.
1. `list_scheduled_tasks`; ler o `SKILL.md` de cada tarefa cujo prompt cite o caminho do vault.
2. Ligar cada uma à rotina do template pelo id ou pelo conteúdo (`atualizar-agenda-<sufixo>` é `atualizar-agenda`). Rotina só do dono, sem prompt no template: listar e não mexer.
3. Achar o prompt atual da rotina no vault:
   - formato novo: `scripts/tarefa-agendada-<nome>.md` (`agenda`, `esquecidos`, ...), texto depois do `---`; prompt-ponteiro em `docs/tarefas-agendadas.md` > Criar;
   - formato antigo: um bloco de código por rotina, na seção `## <id>` de `scripts/tarefa-agendada-agenda.md`.
4. Classificar: **ponteiro** (só manda ler o arquivo da rotina) está em dia só se o arquivo e a seção que ele cita existem no vault depois do merge (ex.: ponteiro do formato antigo para `## esquecidos-semanal` de `tarefa-agendada-agenda.md`, que saiu para `tarefa-agendada-esquecidos.md`); alvo sumido: tratar como divergente e propor o ponteiro do formato novo (passo 5). **Inline**: mostrar ao dono o que diverge do prompt atual e do procedimento que ele cita (ex.: `scripts/atualizar-agenda.md`). Cada trecho velho, citado com a linha nova. Dado pessoal escrito só no prompt (orgs, caminho de ferramenta, projeto Jira, hub de destino) e ausente da Configuração do `CLAUDE.md` ou de `ref/`: propor levar para lá antes de trocar, senão se perde.
5. Propor um prompt-ponteiro por tarefa, com os caminhos já resolvidos:
   - formato novo: o de `docs/tarefas-agendadas.md`, com `<nome>` e `<taskId>`;
   - formato antigo:
     ```
     Leia e siga à risca o prompt (bloco de código) da seção "## <id da rotina>" de <vault>/scripts/tarefa-agendada-agenda.md (rode `git -C "<vault>" pull` antes de ler). Troque cada {{...}} pelo valor da seção Configuração de <vault>/CLAUDE.md. Execução agendada: ninguém acompanha, não pergunte nada. Se o arquivo ou a seção não puderem ser lidos, pare e diga o erro no resumo final.
     ```
6. Aplicar com `update_scheduled_task` (só `prompt`; horário, modelo e título ficam) **só depois do "ok" do dono**, tarefa a tarefa. Depois `run_scheduled_task` de uma delas com o dono por perto e conferir o **resumo** em `list_task_runs`, não só o status.

## Ajustes
- Arquivo que o dono reescreveu de vez e não quer mais receber do template: `--ignorar <caminho>`, depois commitar o json.
- Desfazer uma atualização ainda não commitada: `git reset --hard HEAD` (pedir ok: descarta o merge inteiro).
