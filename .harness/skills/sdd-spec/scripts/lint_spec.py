#!/usr/bin/env python3
"""Validate a set of feature documents without writing or claiming human approval."""

import argparse
import re
from pathlib import Path

from spec_structure import validate_structure

VAGUE_ASSUMPTIONS = re.compile(r"\b(obviamente|deve ser facil|supostamente|assumindo que|etc\.|a definir depois)\b",
                              re.IGNORECASE)

PLACEHOLDER_PATTERNS = (
    re.compile(r"\b(?:TODO|TBD|a definir|a preencher)\b", re.I),
    re.compile(r"^[ \t]*(?:[-*][ \t]+)?placeholder[.!]?[ \t]*$", re.I | re.M),
    re.compile(r"\.\.\."),
)

# Eixo 4 (consequencias de RF): sinais de que a spec MENCIONA constraints/operacoes
# cujas consequencias precisam estar mapeadas (colisao/UNIQUE/race/rollback). Se ha
# constraint mas nao ha vocabulario de consequencia, e sinal de ponto cego.
RF_CONSTRAINT_SIGNALS = [
    re.compile(r"\bUNIQUE\b", re.IGNORECASE),
    re.compile(r"\bderiv(a|ado|ada|ados|adas)\b", re.IGNORECASE),
    re.compile(r"\b(slug|username|handle|codigo de referencia)\b", re.IGNORECASE),
    re.compile(r"\b(estoque|saldo|contador|assento)\b", re.IGNORECASE),
]
RF_CONSEQUENCE_SIGNALS = [
    re.compile(r"\bcolis(ao|oes)\b", re.IGNORECASE),
    re.compile(r"\brace\b|\bconcorrenc", re.IGNORECASE),
    re.compile(r"\brollback\b|\bcompensac", re.IGNORECASE),
    re.compile(r"\bidempot", re.IGNORECASE),
    re.compile(r"\block\b|\botimista\b|\bpessimista\b", re.IGNORECASE),
]

# Eixo 5: coocorrência lexical pede revisão semântica. Uma opção rejeitada e uma
# escolha vigente podem aparecer juntas; o scanner não decide se há contradição.
CONFLICTING_PAIRS = [
    (
        re.compile(r"\bopac(o|a)\b", re.IGNORECASE),
        re.compile(r"\bJWT\b", re.IGNORECASE),
    ),
    (
        re.compile(r"\block otimista\b|\botimista\b", re.IGNORECASE),
        re.compile(r"\block pessimista\b|\bpessimista\b", re.IGNORECASE),
    ),
    (
        re.compile(r"\bhard delete\b", re.IGNORECASE),
        re.compile(r"\bsoft delete\b", re.IGNORECASE),
    ),
    (
        re.compile(r"\bsincron", re.IGNORECASE),
        re.compile(r"\bassincron", re.IGNORECASE),
    ),
]
# Referencia a uma decisao ("conforme decisao ...", "decisao de ...") que deveria
# existir em docs/decisions/.
DECISION_REF = re.compile(
    r"\b(conforme|segundo|ver)\s+(a\s+)?decis(ao|oes)\b", re.IGNORECASE
)


def abort_with_command(feature_id: str, errors: list[str], warnings: list[str]) -> None:
    print("=" * 72)
    print(f"[PORTAO SPEC-LINT FALHOU] Feature: {feature_id}")
    print("=" * 72)
    for err in errors:
        print(f"  [ERRO] {err}")
    for warn in warnings:
        print(f"  [AVISO] {warn}")
    print("-" * 72)
    print("Comando de recuperação (no agente):")
    print(f"  sdd-spec {feature_id} --fix")
    print("=" * 72)


def check_rf_consequences(spec_text: str) -> list[str]:
    """Eixo 4 (heuristica): a spec menciona constraints/valores derivados/recursos
    escassos mas nao tem vocabulario de consequencia (colisao/race/rollback/lock).
    Aponta o ponto cego; o juizo fino fica com consequencias-rf.md."""
    findings: list[str] = []
    has_constraint = any(p.search(spec_text) for p in RF_CONSTRAINT_SIGNALS)
    has_consequence = any(p.search(spec_text) for p in RF_CONSEQUENCE_SIGNALS)
    if has_constraint and not has_consequence:
        findings.append(
            "Eixo 4 (consequencias de RF): a spec cita UNIQUE/valor derivado/recurso "
            "escasso mas nao projeta consequencia (colisao/race/rollback/lock). "
            "Verifique references/consequencias-rf.md."
        )
    return findings


def check_plan_audit(feature_text: str, decisions_files: list[str]) -> list[str]:
    """Sinais para revisão semântica, sem inferir conflito ou fonte ausente."""
    findings: list[str] = []
    for left, right in CONFLICTING_PAIRS:
        if left.search(feature_text) and right.search(feature_text):
            findings.append(
                "Eixo 5 (revisão semântica): opções técnicas aparecem juntas "
                f"('{left.pattern}' / '{right.pattern}'). Confira escolha vigente, "
                "alternativas rejeitadas e fontes em references/step-3-summary-assumptions.md; "
                "coocorrência não comprova contradição."
            )
    if DECISION_REF.search(feature_text) and not decisions_files:
        findings.append(
            "Eixo 5 (revisão semântica): a feature menciona uma decisão e "
            "docs/decisions/ não tem arquivo. Confira a fonte real, que também "
            "pode ser código, ADR, PRD ou entrevista registrada."
        )
    return findings



def infer_project_root(spec_path: Path) -> Path:
    for parent in spec_path.absolute().parents:
        if parent.name == "specs" and parent.parent.name == "docs":
            return parent.parent.parent
    return Path.cwd()


def lint_files(
    spec_path: Path,
    plan_path: Path | None,
    *,
    strict: bool = False,
    project_root: Path | None = None,
    require_plan: bool = True,
    require_template: bool = False,
) -> tuple[list[str], list[str]]:
    project_root = project_root or infer_project_root(spec_path)
    contract_path = spec_path.with_name("contract.md")
    errors = []
    warnings = []
    if not spec_path.is_file():
        return [f"Arquivo de spec ausente: {spec_path}"], []
    if plan_path is None:
        adjacent = spec_path.with_name("plan.md")
        if require_plan or adjacent.is_file():
            plan_path = adjacent
    if plan_path is not None and not plan_path.is_file():
        errors.append(f"Arquivo de plano ausente: {plan_path}")
    try:
        spec_text = spec_path.read_text(encoding="utf-8")
        plan_text = plan_path.read_text(encoding="utf-8") if plan_path and plan_path.is_file() else None
        contract_text = contract_path.read_text(encoding="utf-8") if contract_path.is_file() else None
    except (OSError, UnicodeError) as error:
        return errors + [f"Falha ao ler artefato de spec: {error}"], warnings

    errors.extend(validate_structure(spec_text, plan_text, contract_text, project_root,
                                     require_template=require_template))
    for pattern in PLACEHOLDER_PATTERNS:
        if pattern.search(spec_text):
            errors.append("spec.md: marcador de preenchimento pendente")
            break

    for number, line in enumerate(spec_text.splitlines(), 1):
        if match := VAGUE_ASSUMPTIONS.search(line):
            errors.append(f"spec.md:{number}: suposição vaga: {match[0]}")

    prd_index = project_root / "docs/prd/index.md"
    if prd_index.is_file() and prd_index.stat().st_mtime > spec_path.stat().st_mtime:
        warnings.append("STALENESS: índice do PRD modificado após esta spec; confira as fontes.")
    if contract_text is not None and "P0D" not in contract_text:
        warnings.append("contract.md não lista explicitamente cobertura P0D.")

    decisions_dir = project_root / "docs/decisions"
    decisions_files = [p.name for p in decisions_dir.glob("*.md")]
    (errors if strict else warnings).extend(check_rf_consequences(spec_text))
    warnings.extend(check_plan_audit("\n".join((spec_text, plan_text or "", contract_text or "")), decisions_files))
    return list(dict.fromkeys(errors)), warnings


def lint_spec(
    spec_dir: Path, strict: bool = False, project_root: Path | None = None, require_template: bool = False
) -> int:
    feature_id = spec_dir.name.split("-")[0]
    errors, warnings = lint_files(spec_dir / "spec.md", spec_dir / "plan.md",
                                  strict=strict, project_root=project_root,
                                  require_template=require_template)
    if errors:
        abort_with_command(feature_id, errors, warnings)
        return 1

    print("=" * 72)
    print(f"[PORTAO SPEC-LINT APROVADO] Feature: {feature_id}")
    for warning in warnings:
        print(f"  [AVISO] {warning}")
    print("Validação estrutural concluída. Revise o escopo e a evidência com a pessoa responsável.")
    print("=" * 72)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec_dir", type=Path)
    parser.add_argument("--strict", action="store_true", help="bloqueia também os avisos heurísticos")
    parser.add_argument("--project-root", type=Path, help="origem do PRD, inclusive ao validar rascunho fora de docs/specs")
    parser.add_argument("--require-template", action="store_true", help="rejeita documentos legados sem spec_template")
    args = parser.parse_args()
    return lint_spec(args.spec_dir, args.strict, args.project_root, args.require_template)


if __name__ == "__main__":
    raise SystemExit(main())
