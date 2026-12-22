#!/usr/bin/env python3
"""Validate a PRD tree rendered from the required MiniBrain templates."""

import argparse
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote

INDEX = (
    "Sumário executivo", "Problema e oportunidade", "Público-alvo",
    "Objetivos e métricas de sucesso", "Histórias de usuário", "Funcionalidades",
    "Fora do escopo", "Grafo de dependências", "Critérios de aceite",
)
FEATURE = (
    "Descrição", "Capacidades", "Comportamento esperado", "Critérios de aceite",
    "Segurança", "Fora do escopo", "Tratamento de erros",
)
NFR = ("Descrição", "Critérios de aceite", "Método de medição")
FUNCTIONAL_ID = r"(?:F\d{2,}|FR-\d{3,})"
ID = re.compile(rf"\b{FUNCTIONAL_ID}\b")
NFR_ID = re.compile(r"\bNFR-?\d{2,}\b")
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^)\s]+)\)")
PLACEHOLDER = re.compile(r"\{\{[^{}]+\}\}|^(?:[-*] +)?\s*(?:TODO|TBD|Preencher)\s*\.?\s*$", re.M | re.I)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.S)
MERMAID = re.compile(r"^```mermaid[^\n]*\n(.*?)^```\s*$", re.M | re.S | re.I)
EDGE = re.compile(
    rf"(?=(\b{FUNCTIONAL_ID}\b)(?:\[[^\n]*?\]|\([^\n]*?\))?\s*-->(?:\|[^|\n]*\|)?\s*(\b{FUNCTIONAL_ID}\b))"
)


def key(value: str) -> str:
    plain = unicodedata.normalize("NFKD", value.casefold())
    return "".join(c for c in plain if not unicodedata.combining(c)).strip()


def read(path: Path, issues: list[str]) -> str:
    if path.is_symlink() or not path.is_file():
        issues.append(f"{path}: arquivo obrigatório ausente ou link simbólico")
        return ""
    try:
        contents = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        issues.append(f"{path}: não foi possível ler ({error})")
        return ""
    if not contents.strip():
        issues.append(f"{path}: arquivo vazio")
    if PLACEHOLDER.search(contents):
        issues.append(f"{path}: placeholder de template ou pendência sem conteúdo")
    return contents


def markdown_lines(text: str):
    """Identify published Markdown while retaining fenced payload for diagrams."""
    fence = ""
    for line in COMMENT.sub("", text).splitlines():
        marker = FENCE.fullmatch(line)
        if marker:
            if fence and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
                yield line, True
                continue
            if not fence:
                fence = marker[1]
                yield line, True
                continue
        yield line, bool(fence)


def published_text(text: str) -> str:
    return "\n".join(line for line, code in markdown_lines(text) if not code)


def section_parts(text: str) -> list[tuple[str, str]]:
    """Extract top-level section bodies outside comments and fenced examples."""
    parts: list[tuple[str, str]] = []
    name = ""
    content: list[str] = []
    for line, code in markdown_lines(text):
        match = re.fullmatch(r"##\s+(.+?)\s*", line) if not code else None
        if match:
            parts.append((name, "\n".join(content)))
            name, content = match[1], []
        else:
            content.append(line)
    parts.append((name, "\n".join(content)))
    return parts


def meaningful(text: str) -> bool:
    prose = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    prose = re.sub(r"^#{1,6}[ \t]+[^\n]*$", "", prose, flags=re.M)
    return bool(re.search(r"[^\W\d_]{2,}", prose))


def sections(
    path: Path, text: str, expected: tuple[str, ...], issues: list[str], *, numbered: bool = False
) -> dict[str, str]:
    parts = section_parts(text)
    names = [name for name, _ in parts[1:]]
    result: dict[str, str] = {}
    for index, title in enumerate(expected, 1):
        label = f"{index}. {title}" if numbered else title
        matches = [body for name, body in parts[1:] if key(name) == key(label)]
        if len(matches) != 1 or not meaningful(matches[0]):
            issues.append(f"{path}: seção '{label}' ausente, repetida ou vazia")
        if matches:
            result[title] = matches[0]
    if numbered and [key(name) for name in names] != [
        key(f"{i}. {name}") for i, name in enumerate(expected, 1)
    ]:
        issues.append(f"{path}: o índice deve conter exatamente as seções numeradas de 1 a 9, em ordem")
    return result


def files(root: Path, directory: str, prefix: str, issues: list[str]) -> dict[str, Path]:
    result: dict[str, Path] = {}
    base = root / directory
    if base.is_symlink():
        issues.append(f"{base}: pasta de requisitos não pode ser um link simbólico")
        return result
    for path in sorted(base.glob(f"{prefix}*.md")):
        identifier = FUNCTIONAL_ID if prefix == "F" else r"NFR-?\d{2,}"
        match = re.fullmatch(rf"({identifier})-[a-z0-9]+(?:-[a-z0-9]+)*", path.stem)
        if not match:
            issues.append(f"{path}: nome inválido para arquivo de requisito")
        elif match[1] in result:
            issues.append(f"{path}: ID de requisito repetido: {match[1]}")
        else:
            result[match[1]] = path
    return result


def markdown_rows(block: str) -> list[list[str]]:
    return [
        [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
        for line, code in markdown_lines(block)
        if not code and line.lstrip().startswith("|")
    ]


def verify_links(
    root: Path, block: str, expected: dict[str, Path], label: str, issues: list[str]
) -> None:
    linked = set()
    for target in LINK.findall(published_text(block)):
        file = unquote(target.split("#")[0])
        if file.startswith(("functional/", "non-functional/")):
            path = root / file
            if path not in expected.values():
                other_directory = "non-functional/" if label == INDEX[3] else "functional/"
                if file.startswith(other_directory):
                    issues.append(f"index.md: {label} referencia arquivo desconhecido: {file}")
            else:
                linked.add(path)
    missing = sorted(feature for feature, path in expected.items() if path not in linked)
    if missing:
        issues.append(f"index.md: {label} não vincula: {', '.join(missing)}")


def validate_functional_index(
    block: str, features: dict[str, Path], graph: dict[str, tuple[list[str], int]], issues: list[str]
) -> None:
    columns: dict[str, int] | None = None
    required = {"id", "funcionalidade", "dominio", "onda", "prioridade", "cerimonia", "arquivo"}
    seen: set[str] = set()
    for row in markdown_rows(block):
        headers = [key(cell) for cell in row]
        if not columns and required.issubset(headers):
            columns = {name: headers.index(name) for name in required}
            continue
        if not columns or max(columns.values()) >= len(row):
            continue
        ident = row[columns["id"]]
        if not ID.fullmatch(ident):
            continue
        if ident in seen:
            issues.append(f"index.md: {ident} repetido na tabela de funcionalidades")
        seen.add(ident)
        if ident not in features:
            issues.append(f"index.md: tabela de funcionalidades referencia {ident} inexistente")
            continue
        links = LINK.findall(row[columns["arquivo"]])
        expected_link = "functional/" + features[ident].name
        if not any(unquote(link.split("#")[0]) == expected_link for link in links):
            issues.append(f"index.md: linha {ident} deve vincular {expected_link}")
        wave = graph.get(ident, ([], None))[1]
        if wave is not None and row[columns["onda"]] != str(wave):
            issues.append(f"index.md: onda de {ident} na tabela de funcionalidades diverge do grafo")
        if wave != 0 and row[columns["cerimonia"]] not in {"lean", "full"}:
            issues.append(f"index.md: {ident} precisa de cerimônia lean ou full")
        for field in ("funcionalidade", "dominio", "prioridade"):
            if not meaningful(row[columns[field]]) and not row[columns[field]].isdigit():
                issues.append(f"index.md: {ident} sem valor para {field}")
    if not columns:
        issues.append("index.md: tabela de funcionalidades deve seguir o template com colunas ID, Domínio, Onda, Prioridade, Cerimônia e Arquivo")
    missing = sorted(features.keys() - seen)
    if missing:
        issues.append(f"index.md: tabela de funcionalidades sem linha para: {', '.join(missing)}")


def criterion_rows(
    path: Path, block: str, req_id: str, issues: list[str], *, security: bool = False
) -> bool:
    suffix = "SEC" if security else "AC"
    pattern = re.compile(rf"{req_id}-{suffix}(\d{{2,}})")
    rows = markdown_rows(block)
    headers = (
        ["id", "dimensao", "criterio", "como verificar"] if security
        else ["id", "condicao", "resultado esperado", "como verificar"]
    )
    header_present = any([key(cell) for cell in row] == headers for row in rows)
    ids: set[str] = set()
    for row in rows:
        match = pattern.fullmatch(row[0])
        if not match:
            if re.fullmatch(r"[A-Z0-9-]+-(?:AC|SEC)-?\d+|(?:AC|SEC)-?\d+", row[0]):
                issues.append(f"{path}: critério fora de {req_id}: {row[0]}")
            continue
        if match[1] in ids:
            issues.append(f"{path}: ID de critério repetido: {row[0]}")
        ids.add(match[1])
        if len(row) != len(headers) or any(not meaningful(cell) for cell in row[1:]):
            issues.append(f"{path}: critério {row[0]} sem condição, resultado ou verificação")
    if (ids or not security) and not header_present:
        label = "segurança" if security else "critérios de aceite"
        issues.append(f"{path}: tabela de {label} deve seguir as quatro colunas do template")
    if not ids and not security:
        issues.append(f"{path}: tabela sem critérios de aceite com IDs {req_id}-AC01")
    return bool(ids)


def graph_rows(block: str, issues: list[str]) -> dict[str, tuple[list[str], int]]:
    graph: dict[str, tuple[list[str], int]] = {}
    columns: dict[str, int] | None = None
    required = {"id", "dependencias", "onda"}
    for row in markdown_rows(block):
        headers = [key(cell) for cell in row]
        if not columns and required.issubset(headers):
            columns = {name: headers.index(name) for name in required}
            continue
        if not columns or max(columns.values()) >= len(row):
            continue
        ident = row[columns["id"]]
        if not ID.fullmatch(ident):
            continue
        dependencies = ID.findall(row[columns["dependencias"]])
        wave = row[columns["onda"]]
        if not dependencies and key(row[columns["dependencias"]]) not in {"—", "-", "nenhuma", "none"}:
            issues.append(f"index.md: {ident} sem dependências legíveis; use IDs ou 'Nenhuma'")
        if ident in graph:
            issues.append(f"index.md: {ident} repetido na tabela de dependências")
        if not wave.isdecimal():
            issues.append(f"index.md: onda inválida para {ident}")
            continue
        graph[ident] = (dependencies, int(wave))
    if not graph:
        issues.append("index.md: grafo deve ter tabela com ID, Dependências e Onda")
    return graph


def validate_graph(
    section: str, features: dict[str, Path], graph: dict[str, tuple[list[str], int]], issues: list[str]
) -> None:
    for ident in sorted(features.keys() - graph.keys()):
        issues.append(f"index.md: {ident} ausente na tabela de dependências")
    seen: set[str] = set()
    for ident, (dependencies, wave) in graph.items():
        if ident not in features:
            issues.append(f"index.md: grafo referencia requisito inexistente: {ident}")
        for dep in dependencies:
            if dep not in seen:
                issues.append(f"index.md: dependência {dep} de {ident} ausente ou fora da ordem topológica")
        if len(dependencies) != len(set(dependencies)):
            issues.append(f"index.md: dependência repetida para {ident}")
        expected = max((graph.get(d, ([], 0))[1] for d in dependencies), default=0) + 1
        if wave != expected and not (wave == 0 and not dependencies):
            issues.append(f"index.md: onda {wave} de {ident} deveria ser {expected}")
        seen.add(ident)
    diagrams = MERMAID.findall(section)
    if not diagrams or set(ID.findall("\n".join(diagrams))) != set(graph):
        issues.append("index.md: diagrama Mermaid deve representar todos os IDs do grafo")
    else:
        expected_edges = {(dep, ident) for ident, (deps, _) in graph.items() for dep in deps}
        if set(EDGE.findall("\n".join(diagrams))) != expected_edges:
            issues.append("index.md: arestas Mermaid devem corresponder às dependências da tabela")


def validate_feature(
    ident: str, path: Path, nfrs: dict[str, Path], wave: int | None, issues: list[str]
) -> None:
    text = read(path, issues)
    preamble = section_parts(text)[0][1]
    if not re.search(rf"^#\s+{ident}\b", preamble, re.M):
        issues.append(f"{path}: título não começa com {ident}")
    for label in ("Domínio", "Onda", "Prioridade"):
        match = re.search(rf"\b{label}\*{{0,2}}:\*{{0,2}}\s*([^|\n]+)", preamble, re.I)
        if not match or not match[1].strip():
            issues.append(f"{path}: metadado {label} ausente")
        elif label == "Onda" and wave is not None and match[1].strip().strip("`*") != str(wave):
            issues.append(f"{path}: Onda diverge do grafo (esperada {wave})")
    reference = re.search(r"^>?(?:\s*)\*{0,2}(?:Conforms to|Requisitos não funcionais relacionados):\*{0,2}\s*(.+)$", preamble, re.M | re.I)
    if reference:
        for nfr in NFR_ID.findall(reference[1]):
            if nfr not in nfrs:
                issues.append(f"{path}: requisito transversal inexistente: {nfr}")
    active_sections = FEATURE if wave != 0 else ("Descrição", "Capacidades")
    blocks = sections(path, text, active_sections, issues)
    if wave == 0:
        return
    bdd = blocks.get("Comportamento esperado", "")
    markers = re.findall(
        r"^[ \t]*(?:[-*][ \t]+)?\*{0,2}(Dado|Quando|Então)\b\*{0,2}:?[ \t]*([^\n]*)",
        published_text(bdd), re.I | re.M
    )
    if (
        not markers or any(not meaningful(body) for _, body in markers)
        or [key(marker) for marker, _ in markers] != ["dado", "quando", "entao"] * (len(markers) // 3)
    ):
        issues.append(f"{path}: comportamento esperado exige cenários completos Dado/Quando/Então em ordem")
    criterion_rows(path, blocks.get("Critérios de aceite", ""), ident, issues)
    security = blocks.get("Segurança", "")
    if not criterion_rows(path, security, ident, issues, security=True) and not re.search(
        r"não se aplica|não aplicável|sem superfície|inaplicável", security, re.I
    ):
        issues.append(f"{path}: segurança precisa de critérios SEC ou justificativa de inaplicabilidade")


def validate(root: Path) -> list[str]:
    issues: list[str] = []
    if root.is_symlink():
        return [f"{root}: pasta do PRD não pode ser um link simbólico"]
    index_path = root / "index.md"
    index = sections(index_path, read(index_path, issues), INDEX, issues, numbered=True)
    features = files(root, "functional", "F", issues)
    nfrs = files(root, "non-functional", "NFR", issues)
    if not features:
        issues.append("functional/: nenhum requisito funcional encontrado")
    graph_section = index.get(INDEX[7], "")
    graph = graph_rows(graph_section, issues)
    validate_graph(graph_section, features, graph, issues)
    validate_functional_index(index.get(INDEX[5], ""), features, graph, issues)
    active = {ident: path for ident, path in features.items() if graph.get(ident, ([], 1))[1] > 0}
    for title in (INDEX[4], INDEX[5], INDEX[8]):
        verify_links(root, index.get(title, ""), features if title == INDEX[5] else active, title, issues)
    verify_links(root, index.get(INDEX[3], ""), nfrs, INDEX[3], issues)
    for ident, path in features.items():
        validate_feature(ident, path, nfrs, graph[ident][1] if ident in graph else None, issues)
    for ident, path in nfrs.items():
        text = read(path, issues)
        if not re.search(rf"^#\s+{ident}\b", text, re.M):
            issues.append(f"{path}: título não começa com {ident}")
        blocks = sections(path, text, NFR, issues)
        criterion_rows(path, blocks.get("Critérios de aceite", ""), ident, issues)
        applies = re.search(r"^>?\s*\*{0,2}Applies to:\*{0,2}\s*(.+)$", text, re.M | re.I)
        if applies:
            for feature in ID.findall(applies[1]):
                if feature not in features:
                    issues.append(f"{path}: Applies to referencia requisito inexistente: {feature}")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", default="docs/prd", type=Path)
    args = parser.parse_args()
    issues = validate(args.root)
    if issues:
        print("PRD reprovado na validação estrutural:", file=sys.stderr)
        for issue in issues:
            print(f"- {issue}", file=sys.stderr)
        return 1
    print(f"PRD aprovado na validação estrutural: {args.root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
