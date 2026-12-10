"""Status atual no Jira das chaves citadas em tarefas abertas (via `acli`), para não cobrar o que já avançou.

Uso: python -I -X utf8 scripts/jira_status.py KEY-1 KEY-2 ...   (imprime chave, categoria e status)
Em código: `status(chaves)` -> {chave: (categoria, nome)}; categoria = new | indeterminate | done.
Sem `acli` ou sem login: devolve {} e avisa em stderr (o resto segue).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

CHAVE = re.compile(r"\b[A-Z][A-Z0-9]+-\d+\b")


def acli():
    achado = shutil.which("acli")
    if achado:
        return achado
    winget = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft/WinGet/Links/acli.exe"
    return str(winget) if winget.exists() else None


def _buscar(exe, chaves):
    jql = f"key in ({','.join(chaves)})"
    r = subprocess.run([exe, "jira", "workitem", "search", "--jql", jql, "--fields", "key,status",
                        "--limit", str(len(chaves) + 10), "--json"],
                       capture_output=True, text=True, encoding="utf-8", timeout=120)
    if r.returncode:
        raise RuntimeError(r.stderr.strip() or r.stdout.strip())
    texto = r.stdout[r.stdout.find("["):]
    return {i["key"]: (i["fields"]["status"]["statusCategory"]["key"], i["fields"]["status"]["name"])
            for i in json.loads(texto or "[]")}


def status(chaves):
    chaves = sorted(set(chaves))
    exe = acli()
    if not chaves or not exe:
        if chaves:
            print("aviso: acli não encontrado; status do Jira não conferido", file=sys.stderr)
        return {}
    try:
        return _buscar(exe, chaves)
    except Exception as e:  # uma chave inexistente derruba o JQL inteiro: tentar uma a uma
        print(f"aviso: busca em lote falhou ({str(e)[:120]}); tentando chave a chave", file=sys.stderr)
    out = {}
    for c in chaves:
        try:
            out.update(_buscar(exe, [c]))
        except Exception:
            pass
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for k, (cat, nome) in sorted(status(sys.argv[1:]).items()):
        print(f"{k}\t{cat}\t{nome}")
