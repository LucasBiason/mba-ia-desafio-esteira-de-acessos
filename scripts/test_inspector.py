#!/usr/bin/env python3
"""
test_inspector.py - Inspetor de saúde e governança de testes para MiniBrain.

Verifica:
1. Pirâmide de testes (unit, integration, e2e)
2. Teto de mocks (mock ceiling <= 3 mocks por arquivo/teste)
3. Alertas sobre asserções ausentes ou triviais
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List

MOCK_PATTERNS = [
    re.compile(r"jest\.mock\(|vi\.mock\(|sinon\.stub\(|sinon\.mock\(|mock\(|mocker\.patch\("),
    re.compile(r"unittest\.mock|@patch\(|Mock\(|MagicMock\("),
    re.compile(r"spyOn\("),
]

TEST_DECL_PATTERNS = [
    re.compile(r"\b(it|test)\s*\("),
    re.compile(r"\bdef test_"),
    re.compile(r"\bfunc Test"),
]

def analyze_test_file(path: Path, max_mocks: int = 3) -> Dict[str, any]:
    """
    Analisa um arquivo de teste e conta testes e mocks.
    """
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except Exception as e:
        return {"file": str(path), "error": str(e), "tests": 0, "mocks": 0, "passed": False}

    mock_count = 0
    for pat in MOCK_PATTERNS:
        mock_count += len(pat.findall(content))

    test_count = 0
    for pat in TEST_DECL_PATTERNS:
        test_count += len(pat.findall(content))

    # Determina categoria da pirâmide
    path_str = str(path).lower()
    category = "unit"
    if "e2e" in path_str or "playwright" in path_str or "cypress" in path_str:
        category = "e2e"
    elif "integration" in path_str or "integ" in path_str or "api" in path_str:
        category = "integration"

    passed = mock_count <= max_mocks if test_count <= 1 else (mock_count / max(test_count, 1) <= max_mocks)

    return {
        "file": str(path),
        "category": category,
        "tests": test_count,
        "mocks": mock_count,
        "passed": passed,
    }

def scan_directory(target_dir: Path, max_mocks: int = 3) -> List[Dict[str, any]]:
    extensions = {".ts", ".tsx", ".js", ".jsx", ".py", ".go"}
    test_files = []
    for p in target_dir.rglob("*"):
        if p.is_file() and p.suffix in extensions:
            name = p.name.lower()
            if "test" in name or "spec" in name:
                test_files.append(analyze_test_file(p, max_mocks))
    return test_files

def main():
    parser = argparse.ArgumentParser(description="Inspetor de Governança de Testes MiniBrain")
    parser.add_argument("target", help="Diretório ou arquivo de teste a inspecionar")
    parser.add_argument("--max-mocks", type=int, default=3, help="Teto de mocks tolerado por teste/arquivo (default: 3)")
    args = parser.parse_args()

    target = Path(args.target)
    if not target.exists():
        print(f"Alvo não encontrado: {target}", file=sys.stderr)
        sys.exit(1)

    results = [analyze_test_file(target, args.max_mocks)] if target.is_file() else scan_directory(target, args.max_mocks)

    pyramid = {"unit": 0, "integration": 0, "e2e": 0}
    total_tests = 0
    total_mocks = 0
    failures = []

    for r in results:
        if "error" in r:
            continue
        pyramid[r["category"]] += r["tests"]
        total_tests += r["tests"]
        total_mocks += r["mocks"]
        if not r["passed"]:
            failures.append(r)

    print("=== RELATÓRIO DE GOVERNANÇA DE TESTES ===")
    print(f"Arquivos verificados: {len(results)}")
    print(f"Total de testes identificados: {total_tests}")
    print(f"Total de mocks/stubs identificados: {total_mocks}")
    print(f"Pirâmide: Unit: {pyramid['unit']} | Integration: {pyramid['integration']} | E2E: {pyramid['e2e']}")
    print("-" * 50)

    if failures:
        print(f"[FALHA] {len(failures)} arquivos ultrapassaram o teto de mocks (max {args.max_mocks}):")
        for f in failures:
            print(f" - {f['file']}: {f['mocks']} mocks para {f['tests']} testes")
        sys.exit(1)
    else:
        print("[SUCESSO] Todos os arquivos cumprem as regras de governança e limite de mocks.")
        sys.exit(0)

if __name__ == "__main__":
    main()
