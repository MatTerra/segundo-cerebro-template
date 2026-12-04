---
name: worklog
description: Reconstrói o dia (ou a semana) do dono a partir de sessões do Claude Code, commits, reuniões, diário e cards Jira tocados, propõe a tabela de worklog por card e só lança no Jira após "ok" explícito. Também confere um mês atrás de dias sem lançamento. Use para "lançar horas", "worklog", "o que fiz ontem/hoje/na semana", "/worklog check YYYY-MM", "que dias faltam lançar?".
argument-hint: "[YYYY-MM-DD | YYYY-MM-DD..YYYY-MM-DD | check YYYY-MM]"
---

# /worklog

Escrita no Jira é externa: **nada é lançado sem "ok" explícito do dono para aquela tabela exata.** Tabela mudou, novo "ok".
Sem Jira configurado: fazer só os passos 1–4 (reconstrução do dia no diário).

Princípios:
- **O diário é a fonte; o Jira é alimentado por ele.** Linha só vai ao Jira depois de estar no Worklog sugerido do diário, e só ganha `✅` depois que o Jira aceitou. Assim o lançamento pode ser refeito sem duplicar.
- **Dia de trabalho = 06:00 → 06:00.** Madrugada conta no dia anterior; a linha mantém a data real do calendário (bloco 22:40–00:50 vira `DD 22:40–23:59` e `DD+1 00:00–00:50`; 23:59 vale meia-noite).
- **Evidência antes de horas.** Sessões e commits dizem QUANDO houve trabalho, não QUANTO. Nunca somar blocos de sessão como horas.
- **O que o dono já escreveu é fato.** Horários do `Turno:` e linhas que ele mesmo pôs no Worklog sugerido: completar, nunca reescrever sem ele pedir.

## 1. Período
Padrão: hoje. Datas relativas → absolutas. Semana = seg..sex; "ontem" numa segunda: perguntar se é sexta ou o fim de semana. Conferir se o dia já tem `✅ lançado` no diário.
Ver o que já existe no Jira para o período:
`acli jira workitem search --jql "worklogAuthor = currentUser() AND worklogDate >= <ini> AND worklogDate <= <fim>" --fields "key,summary" --limit 50`.

## 2. Evidência (em paralelo)
- **Sessões e git**: `python -I -X utf8 scripts/evidencia_dia.py <dia> --repos "<pasta dos repositórios>" --autor "<autor git>"` (valores da Configuração). Dá, por sessão do Claude Code, título, pasta, branch, blocos, prompts do dono e chaves Jira citadas; e os commits do autor em todos os branches, com as chaves. Ler o transcript de uma sessão só se os prompts forem curtos demais para saber o que foi feito.
- **Reuniões**: fonte configurada (Fellow `search_meetings`, Roam `meeting_list`, agenda Outlook) no período: título, início, fim. Duração = fim − início.
  Convite na agenda não prova presença: validar cada reunião nas fontes de reunião configuradas (participantes, gravação, transcrição) antes de contar; perguntar ao dono só o que ficar sem evidência.
  Roam: `conversation_list` dá segundos de presença por conversa, não entrada/saída (conversa longa de sala em que o dono ficou ~10 min costuma ser a daily). `chat_search` usa limites de data em meia-noite UTC (21:00 da véspera em -03:00): alargar um dia e filtrar. Mensagens de chat explicam bem uma call curta sem contexto.
  Call é trabalho mesmo sem sessão nem commit.
- **Vault**: `diario/<dia>.md` (Feito, `Turno:`) e `git log --since --until` do próprio vault (gestão/planejamento).
- **Jira**: cards que o dono atualizou, comentou ou transicionou no período. Commits e worklogs de colegas são contexto, não tempo do dono (exceto review e call de que ele participou).

## 3. Períodos, não horas
- Juntar a evidência em **períodos** (trechos contínuos com buracos de até ~20–30 min), cada um com o que aconteceu, o card provável e a fonte.
- Sessões paralelas embaralham atribuição: commit do card A dentro de período do card B. Mostrar as chaves vistas em cada período; não "corrigir" sozinho.
- Total do dia = linha `Turno:` do diário (`/turno`). Sem ela, mostrar os períodos e **perguntar o horário real** ("entrei 8h, almoço 12h–13h, saí 18h"). Não estimar total pelos blocos.
- Preencher o horário confirmado: esticar o período vizinho quando o buraco é plausivelmente o mesmo trabalho; buraco longo ou sem relação vai para o card balde de [[buckets-worklog]] com o que provavelmente foi feito, e dizer isso.

## 4. Mapear e propor
- Card próprio do trabalho (branch, PR, mensagem de commit, título da sessão); senão épico da frente; senão card balde de [[buckets-worklog]], respeitando as regras de lá. Card desconhecido: consultar no Jira. Ambíguo: perguntar oferecendo 2–3 candidatos; não jogar no balde só por não saber o card.
- Blocos de 0,5 h salvo regra diferente em [[buckets-worklog]].
- Escrever a tabela em `diario/<dia>.md` > Worklog sugerido (um bloco por dia):
| card (chave + título do Jira) | início | horas | o quê |
|---|---|---|---|
Coluna card sempre com chave **e título** (`acli jira workitem view <KEY>`): ninguém decora número de card.
Mostrar ao dono com total por dia e as lacunas (horas sem evidência). Perguntar o que falta; não inventar.
- Decisão nova de mapeamento ou de redação dita pelo dono → `ref/buckets-worklog.md` na hora (avisar em uma linha).

## 5. Lançar (só após "ok")
- O `acli` não tem comando de worklog. Lançar por MCP Atlassian (`addWorklogToJiraIssue` ou equivalente), uma chamada por linha: card, tempo, início, comentário conforme [[buckets-worklog]].
- **Início no formato exato** `YYYY-MM-DDTHH:MM:SS.000-0300` (offset do fuso, sem `:`). Formato errado devolve 400 em todas as linhas.
- **Duplicata**: antes de cada lançamento, ler os worklogs do dono no card; mesmo início e mesma duração (ou 1 min a menos em linha que termina 23:59) = já lançado → marcar no diário e não lançar de novo.
- **Primeiro uma linha**: lançar uma, ler de volta no Jira (início, duração, autor) e só então o resto.
- Card concluído aceita worklog: não pular.
- Marcar cada linha no diário logo que o Jira aceitar (`✅` na linha); falha → registrar o erro na linha e seguir. Rodar de novo retoma das linhas sem `✅`. Bloco inteiro lançado → `✅ lançado YYYY-MM-DD` no cabeçalho.
- Se o MCP falhar de vez: entregar a tabela pronta para o dono lançar à mão e dizer o erro.
- Conferir no fim com a busca `worklogAuthor` do passo 1; "0 lançados" suspeito → mesma busca num período sabidamente lançado, como controle.
- Depois: `/fechar`.

## Conferência do mês (`/worklog check YYYY-MM`)
Só relata; não muda nada.
1. Dias úteis do mês até ontem (feriados e ausências em `equipe.md`, se existir).
2. Por dia: total de `Turno:` do diário, `✅ lançado` ou não, horas no Jira (`worklogAuthor = currentUser() AND worklogDate = <dia>` e somar os worklogs do dono) e se há evidência (`evidencia_dia.py`).
3. Tabela: dia, turno, Jira, diferença, evidência sem lançamento. Separar lacuna real (trecho de commits, call) de ruído (prompt solto perto da borda de um período). Dia curto não é lacuna automática (meio período, folga, feriado): perguntar antes de completar.
4. Oferecer completar os dias com lacuna real pelo fluxo normal (passos 1–5), um dia por vez.
