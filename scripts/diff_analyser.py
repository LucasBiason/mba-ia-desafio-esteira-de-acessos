#!/usr/bin/env python3
"""
diff_analyser.py - Analisador cirúrgico de diffs git para esteira SDD MiniBrain.

Filtra arquivos de lockfile, binários e minificados para focar a análise
nos arquivos de código e documentação que importam para revisão e entrega.
Reduz drasticamente o ruído e o consumo de tokens.
"""

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

# Padrões ignorados por padrão (ruído de lockfile, minificados, assets)
IGNORED_PATTERNS = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "poetry.lock",
    "Gemfile.lock",
    "Cargo.lock",
    "composer.lock",
    ".min.js",
    ".min.css",
    ".map",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".svg",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".eot",
}

def should_ignore_file(filepath: str) -> bool:
    """
    Verifica se um arquivo deve ser ignorado no diff focado.

    >>> should_ignore_file("package-lock.json")
    True
    >>> should_ignore_file("apps/web/src/Button.tsx")
    False
    >>> should_ignore_file("dist/bundle.min.js")
    True
    """
    name = Path(filepath).name.lower()
    if name in IGNORED_PATTERNS:
        return True
    for pat in IGNORED_PATTERNS:
        if pat.startswith(".") and name.endswith(pat):
            return True
    return False

def get_git_diff_summary(staged: bool = False, base: str = "HEAD") -> Tuple[List[Dict[str, any]], int, int]:
    """
    Obtém estatísticas de diff filtradas.
    """
    cmd = ["git", "diff", "--numstat"]
    if staged:
        cmd.append("--staged")
    elif base:
        cmd.append(base)

    try:
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Erro ao executar git diff: {e.stderr}", file=sys.stderr)
        return [], 0, 0

    files_stat = []
    total_added = 0
    total_deleted = 0

    for line in res.stdout.strip().splitlines():
        if not line.strip():
            continue
        parts = line.split(maxsplit=2)
        if len(parts) < 3:
            continue
        add_str, del_str, path = parts
        if should_ignore_file(path):
            continue

        added = int(add_str) if add_str.isdigit() else 0
        deleted = int(del_str) if del_str.isdigit() else 0

        files_stat.append({
            "path": path,
            "added": added,
            "deleted": deleted,
            "total": added + deleted,
        })
        total_added += added
        total_deleted += deleted

    return files_stat, total_added, total_deleted

def main():
    parser = argparse.ArgumentParser(description="Analisador de Diff Git Cirúrgico")
    parser.add_argument("--staged", action="store_true", help="Analisa mudanças em staged")
    parser.add_argument("--base", default="HEAD", help="Base para comparação (default: HEAD)")
    parser.add_argument("--max-lines", type=int, default=500, help="Alerta se total de linhas exceder o limite")
    args = parser.parse_args()

    files, added, deleted = get_git_diff_summary(staged=args.staged, base=args.base)

    print("=== RELATÓRIO CIRÚRGICO DE DIFF ===")
    print(f"Arquivos analisados (excluindo locks/assets): {len(files)}")
    print(f"Linhas adicionadas: +{added} | Linhas removidas: -{deleted} | Total: {added + deleted}")
    print("-" * 50)

    for f in sorted(files, key=lambda x: x["total"], reverse=True):
        print(f"{f['path']}: +{f['added']} -{f['deleted']}")

    print("-" * 50)
    if (added + deleted) > args.max_lines:
        print(f"[ALERTA] Diff excede {args.max_lines} linhas ({added + deleted} linhas). Considere dividir em SIs menores.")
        sys.exit(1)
    else:
        print("[OK] Diff dentro do limite aceitável de complexidade para revisão.")
        sys.exit(0)

if __name__ == "__main__":
    main()
