#!/usr/bin/env python3
"""Clona os repositórios de uma organização do GitHub e atualiza os que já existem.

Requisitos: Python 3.9+, `git` e `gh` (GitHub CLI) logado (`gh auth login`).

Uso:
    python3 sincronizar_repos.py                    # org acao-da-cidadania, na pasta padrão
    python3 sincronizar_repos.py --dry-run          # só mostra o que faria
    python3 sincronizar_repos.py --sem-arquivados   # ignora repositórios arquivados
    python3 sincronizar_repos.py --org outra-org --pasta ~/workspaces/outra

O que faz com cada repositório:
    - não existe na pasta  -> `git clone` (protocolo SSH)
    - já existe            -> `git fetch --all --prune` e `git pull --ff-only`
                              na branch em que ele já está

O que nunca faz: trocar de branch, `merge`, `rebase`, `reset`, `stash`, `clean`
ou apagar arquivo. Mudanças locais não commitadas ficam como estão, e um pull que
não puder ser feito sem merge é só relatado.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ORG_PADRAO = "acao-da-cidadania"
PASTA_PADRAO = Path.home() / "workspaces" / "acao-da-cidadania"


@dataclass
class Resultado:
    nome: str
    acao: str  # clonado | atualizado | em-dia | falhou | ignorado | simulado
    detalhe: str = ""


def executa(args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True)


def lista_repositorios(org: str) -> list[dict]:
    r = executa(
        ["gh", "repo", "list", org, "--limit", "1000", "--json", "name,isArchived,visibility"]
    )
    if r.returncode != 0:
        sys.exit(f"Não consegui listar os repositórios de {org}: {r.stderr.strip()}")
    return sorted(json.loads(r.stdout), key=lambda x: x["name"].lower())


def ultima_linha(texto: str) -> str:
    linhas = [l for l in texto.strip().splitlines() if l.strip()]
    return linhas[-1].strip() if linhas else ""


def sincroniza(org: str, repo: dict, pasta: Path, dry_run: bool) -> Resultado:
    nome = repo["name"]
    destino = pasta / nome

    if not destino.exists():
        if dry_run:
            return Resultado(nome, "simulado", "seria clonado")
        r = executa(["git", "clone", "--quiet", f"git@github.com:{org}/{nome}.git", str(destino)])
        if r.returncode != 0:
            return Resultado(nome, "falhou", f"clone: {ultima_linha(r.stderr)}")
        return Resultado(nome, "clonado")

    if not (destino / ".git").exists():
        return Resultado(nome, "ignorado", "a pasta existe, mas não é um repositório git")

    branch = executa(["git", "branch", "--show-current"], destino).stdout.strip() or "(HEAD solto)"
    alteracoes = len(executa(["git", "status", "--porcelain"], destino).stdout.splitlines())
    nota = f"branch {branch}" + (f", {alteracoes} alteração(ões) local(is) mantida(s)" if alteracoes else "")

    if dry_run:
        return Resultado(nome, "simulado", f"seria atualizado ({nota})")

    r = executa(["git", "fetch", "--quiet", "--all", "--prune"], destino)
    if r.returncode != 0:
        return Resultado(nome, "falhou", f"fetch: {ultima_linha(r.stderr)}")

    if branch == "(HEAD solto)":
        return Resultado(nome, "ignorado", "HEAD solto: fetch feito, pull não se aplica")

    antes = executa(["git", "rev-parse", "HEAD"], destino).stdout.strip()
    r = executa(["git", "pull", "--quiet", "--ff-only"], destino)
    if r.returncode != 0:
        return Resultado(nome, "falhou", f"pull ({nota}): {ultima_linha(r.stderr) or ultima_linha(r.stdout)}")
    depois = executa(["git", "rev-parse", "HEAD"], destino).stdout.strip()
    mudou = antes != depois
    return Resultado(nome, "atualizado" if mudou else "em-dia", nota)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--org", default=ORG_PADRAO, help=f"organização do GitHub (padrão: {ORG_PADRAO})")
    ap.add_argument("--pasta", type=Path, default=PASTA_PADRAO, help=f"onde ficam os repositórios (padrão: {PASTA_PADRAO})")
    ap.add_argument("--dry-run", action="store_true", help="mostra o que faria, sem clonar nem atualizar")
    ap.add_argument("--sem-arquivados", action="store_true", help="ignora repositórios arquivados")
    ap.add_argument("--paralelo", type=int, default=4, metavar="N", help="repositórios processados ao mesmo tempo (padrão: 4)")
    args = ap.parse_args()

    pasta = args.pasta.expanduser().resolve()
    pasta.mkdir(parents=True, exist_ok=True)

    repos = lista_repositorios(args.org)
    if args.sem_arquivados:
        repos = [r for r in repos if not r["isArchived"]]
    print(f"{len(repos)} repositórios em {args.org}; pasta: {pasta}" + ("  [simulação]" if args.dry_run else ""))

    with ThreadPoolExecutor(max_workers=max(1, args.paralelo)) as pool:
        resultados = list(pool.map(lambda r: sincroniza(args.org, r, pasta, args.dry_run), repos))

    for r in resultados:
        print(f"{r.acao:<11} {r.nome:<30} {r.detalhe}")

    contagem: dict[str, int] = {}
    for r in resultados:
        contagem[r.acao] = contagem.get(r.acao, 0) + 1
    print("\nResumo: " + ", ".join(f"{n} {a}" for a, n in sorted(contagem.items())))
    return 1 if contagem.get("falhou") else 0


if __name__ == "__main__":
    sys.exit(main())
