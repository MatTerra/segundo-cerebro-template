"""Evidência de um dia de trabalho para o /worklog: sessões do Claude Code e commits git.

Uso: python -I -X utf8 scripts/evidencia_dia.py YYYY-MM-DD --repos <pasta dos repos> --autor "<autor git>" [--gap 20]

Dia de trabalho = 06:00 do dia até 06:00 do dia seguinte (madrugada conta no dia anterior).
Sessões: uma por transcript em ~/.claude/projects/*/*.jsonl com atividade na janela: título,
pasta, branch, blocos de atividade (intervalo > --gap minutos abre bloco novo), prompts do dono
e chaves Jira citadas. Fork de sessão que repete os mesmos prompts aparece uma vez só.
Git: commits do autor em todos os branches de cada repo da pasta (worktree compartilha o
histórico do repo principal), com as chaves Jira da mensagem e do branch.

Blocos dizem QUANDO houve trabalho, não QUANTO: nunca somar blocos como horas.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

CHAVE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")
RUIDO = ("system-reminder", "command-", "local-command", "task-notification", "desktop-app", "side-sessions", "scheduled-task")


def janela(dia):
    ini = dt.datetime.combine(dia, dt.time(6))
    return ini, ini + dt.timedelta(days=1)


def texto(c):
    if isinstance(c, str):
        return c
    return "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict) and x.get("type") == "text")


def ruido(t):
    return not t or (t.startswith("<") and any(k in t[:60] for k in RUIDO))


def sessoes(ini, fim, gap):
    raiz = Path.home() / ".claude" / "projects"
    achadas = []
    for f in glob.glob(str(raiz / "*" / "*.jsonl")):
        if os.path.getmtime(f) < ini.timestamp():
            continue
        titulo = cwd = branch = None
        marcas, prompts = [], []
        with open(f, encoding="utf-8", errors="replace") as fh:
            for linha in fh:
                try:
                    e = json.loads(linha)
                except ValueError:
                    continue
                t = e.get("type")
                if t in ("ai-title", "custom-title") or (t == "summary" and not titulo):
                    titulo = e.get("customTitle") or e.get("aiTitle") or e.get("summary") or titulo
                ts = e.get("timestamp")
                if not ts or t not in ("user", "assistant"):
                    continue
                quando = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().replace(tzinfo=None)
                if not ini <= quando < fim:
                    continue
                cwd = e.get("cwd") or cwd
                branch = e.get("gitBranch") or branch
                marcas.append(quando)
                if t != "user" or e.get("isMeta") or e.get("isSidechain") or e.get("isCompactSummary"):
                    continue
                c = (e.get("message") or {}).get("content")
                if isinstance(c, list) and any(isinstance(x, dict) and x.get("type") == "tool_result" for x in c):
                    continue
                p = texto(c).strip()
                if not ruido(p):
                    prompts.append((quando, " ".join(p.split())[:240]))
        if not prompts:  # sem prompt do dono (ex.: tarefa agendada) não é evidência
            continue
        marcas.sort()
        blocos, a, b = [], marcas[0], marcas[0]
        for m in marcas[1:]:
            if m - b > gap:
                blocos.append((a, b))
                a = m
            b = m
        blocos.append((a, b))
        achadas.append((marcas[0], Path(f).stem[:8], titulo, cwd, branch, blocos, prompts))
    achadas.sort()
    print(f"## Sessões Claude Code ({len(achadas)})")
    vistos = {}  # (quando, prompt) -> sessão que já mostrou (fork repete os prompts do pai)
    for _, sid, titulo, cwd, branch, blocos, prompts in achadas:
        chaves = sorted(set(CHAVE.findall(" ".join([titulo or "", branch or ""] + [p for _, p in prompts]))))
        print(f"\n### {sid} | {titulo} | {Path(cwd or '').name} | {branch}")
        print("  blocos:", ", ".join(f"{x:%H:%M}-{y:%H:%M}" for x, y in blocos))
        if chaves:
            print("  cards:", ", ".join(chaves))
        repetidos = {}
        for w, p in prompts:
            if (w, p) in vistos:
                repetidos[vistos[(w, p)]] = repetidos.get(vistos[(w, p)], 0) + 1
                continue
            vistos[(w, p)] = sid
            print(f"  {w:%d/%m %H:%M} > {p}")
        for outra, n in repetidos.items():
            print(f"  (+{n} prompts já listados em {outra}: sessão bifurcada)")


def commits(ini, fim, pasta, autor):
    print("\n## Git")
    desde, ate = ini.strftime("%Y-%m-%dT%H:%M:00"), fim.strftime("%Y-%m-%dT%H:%M:00")
    for repo in sorted(Path(pasta).iterdir()):
        if not (repo / ".git").exists():
            continue
        r = subprocess.run(["git", "-C", str(repo), "log", "--all", f"--author={autor}", f"--since={desde}",
                            f"--until={ate}", "--date=format-local:%d/%m %H:%M", "--format=%ad | %D | %s"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not r.stdout.strip():
            continue
        print(f"\n### {repo.name}")
        for linha in r.stdout.strip().splitlines():
            chaves = sorted(set(CHAVE.findall(linha)))
            print(f"  {linha}" + (f"  [{', '.join(chaves)}]" if chaves else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dia")
    ap.add_argument("--repos", required=True, help="pasta dos repositórios (Configuração do CLAUDE.md)")
    ap.add_argument("--autor", required=True, help="autor git do dono")
    ap.add_argument("--gap", type=int, default=20, help="minutos sem atividade que separam blocos")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    dia = dt.date.fromisoformat(a.dia)
    ini, fim = janela(dia)
    print(f"# Dia {dia:%a %d/%m/%Y}: {ini:%d/%m %H:%M} -> {fim:%d/%m %H:%M}\n")
    sessoes(ini, fim, dt.timedelta(minutes=a.gap))
    commits(ini, fim, a.repos, a.autor)


if __name__ == "__main__":
    main()
