#!/usr/bin/env python3
"""Confere limites estruturais das APIs Python sem gravar relatórios."""

import argparse
import ast
import os
from pathlib import Path
import re

DML = re.compile(r"\b(?:INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM)\b", re.I)
PERSISTENCE_CALLS = {"execute", "scalar", "scalars", "query", "flush", "commit", "rollback"}
HTTP_METHODS = {"get", "post", "put", "patch", "delete", "options", "head"}
EXCLUDED_PARTS = {"tests", "__pycache__", ".venv", "venv", "node_modules", ".git",
                  "vault", ".vault", ".ssh", ".aws", ".gnupg"}


def excluded(path):
    """Recusa caminhos protegidos antes de enumerar ou abrir seu conteúdo."""
    return any(part.casefold() in EXCLUDED_PARTS or part.casefold().startswith(".env")
               for part in path.parts)


def source_files(root, issues):
    if excluded(root):
        return []
    if any(path.is_symlink() for path in (root, *root.absolute().parents)):
        issues.append(f"{root}:1: caminho simbólico não inspecionado")
        return []
    if root.is_file():
        return [root] if root.suffix == ".py" else []
    paths = []

    def walk_error(exc):
        issues.append(f"{exc.filename or root}:1: não foi possível enumerar o diretório")

    for current, directories, files in os.walk(root, followlinks=False, onerror=walk_error):
        parent = Path(current)
        retained = []
        for name in sorted(directories):
            path = parent / name
            if excluded(path):
                continue
            if path.is_symlink():
                issues.append(f"{path}:1: diretório simbólico não inspecionado")
            else:
                retained.append(name)
        directories[:] = retained
        for name in sorted(files):
            path = parent / name
            if path.suffix != ".py" or excluded(path):
                continue
            if path.is_symlink():
                issues.append(f"{path}:1: arquivo Python simbólico não inspecionado")
                continue
            paths.append(path)
    return paths


def inspect_file(path):
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeError) as exc:
        return [(getattr(exc, "lineno", 1), "Python inválido")]
    except OSError:
        return [(1, "não foi possível ler o arquivo Python")]
    findings = []
    parts = set(path.parts)
    constrained = bool(parts & {"routers", "views", "controllers", "validators", "serializers"})
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    if len(classes) > 1:
        findings.append((classes[1].lineno, "mais de uma classe no arquivo"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and DML.search(node.value):
            findings.append((node.lineno, "escrita SQL textual; usar ORM no repository"))
        if constrained and isinstance(node, ast.Attribute) and node.attr in {"session", "engine", "connection"}:
            findings.append((node.lineno, "infraestrutura de persistência fora do repository"))
        if constrained and isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
            if node.func.attr in PERSISTENCE_CALLS:
                findings.append((node.lineno, "chamada de persistência fora do repository"))
        if isinstance(node, ast.ImportFrom) and parts & {"routers", "views", "serializers"}:
            if any(segment in (node.module or "").split(".") for segment in ("repositories", "models", "persistence")):
                findings.append((node.lineno, "router/serializer importa persistência"))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for decorator in node.decorator_list:
                if not isinstance(decorator, ast.Call) or not isinstance(decorator.func, ast.Attribute):
                    continue
                if decorator.func.attr not in HTTP_METHODS:
                    continue
                if path.name in {"main.py", "app.py"}:
                    findings.append((node.lineno, "composição contém endpoint de negócio"))
                if decorator.args and isinstance(decorator.args[0], ast.Constant) and decorator.args[0].value == "/health":
                    findings.append((node.lineno, "health deve ser fornecido pelo toolkit"))
        if isinstance(node, ast.Call):
            for keyword in node.keywords:
                if keyword.arg in {"docs_url", "openapi_url"} and isinstance(keyword.value, ast.Constant) and keyword.value.value is None:
                    findings.append((node.lineno, "documentação do serviço desabilitada"))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    count = 0
    issues = []
    for root in args.paths:
        if not root.exists():
            parser.error(f"Caminho inexistente: {root}")
        paths = source_files(root, issues)
        if not paths:
            issues.append(f"{root}:1: nenhum arquivo Python de aplicação elegível")
        for path in paths:
            count += 1
            for line, reason in inspect_file(path):
                issues.append(f"{path}:{line}: {reason}")
    for issue in issues:
        print(issue)
    if not issues:
        print(f"Gate de camadas aprovado em {count} arquivos. A revisão semântica continua necessária.")
    raise SystemExit(bool(issues))


if __name__ == "__main__":
    main()
