"""Deterministic checks for the MiniBrain feature template and older documents."""

import re
import unicodedata
from pathlib import Path

SECTIONS = (
    ("Visão técnica", "Technical Overview", "Visão geral técnica", "Technical Vision"),
    ("Impacto arquitetural", "Architecture Impact", "Impacto na arquitetura", "Architectural Impact"),
    ("Decisões técnicas", "Technical Decisions"),
    ("Visão de componentes", "Component Overview", "Component View", "Componentes"),
    ("Contratos de interface", "API Contracts", "Contratos de API", "Contratos"),
    ("Modelo de dados", "Data Model", "Modelagem de dados"),
    ("Estratégia de testes", "Testing Strategy", "Test Strategy"),
)
LEGACY_SECTIONS = ("Contexto", "Requisitos Funcionais", "Arquitetura",
                   "Modelagem de Dados", "Casos de Borda", "Plano de Testes")
HEADING = re.compile(r"^[ \t]{0,3}(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$")
NUMBERED = re.compile(r"^(\d+)[.)]\s*(.*)$")
FENCE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
COMMENT = re.compile(r"<!--.*?(?:-->|\Z)", re.DOTALL)
FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---[ \t]*(?:\n|\Z)", re.DOTALL)
STANDALONE_MARKER = re.compile(r"^\s*(?:[-_*#>|.:\[\]\s]|`)+$")
EMPTY_PLACEHOLDER = re.compile(
    r"\{\{[^{}\n]+\}\}|\b(?:TODO|TBD|a definir|a preencher)\b"
    r"|^[ \t]*(?:[-*][ \t]+)?placeholder[.!]?[ \t]*$", re.I | re.M,
)
CRITERION = re.compile(r"\b(?:F\d+|FR-\d{3,}|NFR-?\d+)-(?:AC|SEC)\d+\b")
SOURCE = re.compile(r"docs/prd/functional/(F\d+|FR-\d{3,})-[a-z0-9][a-z0-9-]*\.md")
NFR_REF = re.compile(r"\bNFR-?\d+\b")
NFR_FILE = re.compile(r"NFR-?\d+-[a-z0-9][a-z0-9-]*\.md")
WORD = re.compile(r"(?u)[^\W\d_]+")
SI = re.compile(r"\bSI\d+\.\d+\b", re.I)
OLD_STEP = re.compile(r"\b(?:step|passo)\s+\d+\b", re.I)
ITEM = re.compile(r"^\s*[-*]\s+\*\*((?:API|UI|E2E)-[A-Z0-9-]+-\d+)\*\*\s+"
                  r"\((P0D|deferred),\s*([^\n]+)\)\s*[—–-]\s*(.+)$", re.I | re.M)


def normalize(value: str) -> str:
    return "".join(char for char in unicodedata.normalize("NFD", value.casefold())
                   if unicodedata.category(char) != "Mn").strip()


def split_document(text: str) -> tuple[dict[str, str], str]:
    text = text.lstrip("\ufeff")
    match = FRONTMATTER.match(text)
    if not match:
        return {}, text
    fields = {}
    for line in match.group(1).splitlines():
        if field := re.fullmatch(r"([a-z_]+):\s*(.*)", line):
            fields[field[1]] = field[2].strip().strip("'\"")
    return fields, text[match.end():]


def markdown_lines(text: str):
    """Yield lines outside comments with an indicator for fenced code."""
    fence = ""
    for line in COMMENT.sub("", text).splitlines():
        if marker := FENCE.match(line):
            if fence and marker[1].startswith(fence) and not marker[2].strip():
                fence = ""
                yield line, True
                continue
            if not fence:
                fence = marker[1]
                yield line, True
                continue
        yield line, bool(fence)


def headings(text: str, *, minimum: int = 1):
    """Collect headings and payload, keeping deeper subsections inside each block."""
    lines = list(markdown_lines(text))
    headers = []
    for number, (line, code) in enumerate(lines):
        if not code and (match := HEADING.fullmatch(line)) and len(match[1]) >= minimum:
            headers.append((number, len(match[1]), match[2].strip()))
    for index, level, title in headers:
        end = next((following for following, depth, _ in headers
                    if following > index and depth <= level), len(lines))
        payload = "\n".join(line for line, _ in lines[index + 1:end])
        yield level, title, payload


def cells(line: str) -> list[str]:
    line = line.strip()
    if not line.startswith("|"):
        return []
    return [part.strip() for part in re.split(r"(?<!\\)\|", line.strip("|"))]


def separator(line: str) -> bool:
    parts = cells(line)
    return bool(parts) and all(re.fullmatch(r":?-{2,}:?", cell) for cell in parts)


def has_content(text: str, minimum_words: int = 3) -> bool:
    """Reject headers, empty tables, filler and ID-only evidence."""
    lines = list(markdown_lines(text))
    words = 0
    for index, (line, code) in enumerate(lines):
        if (not line.strip() or STANDALONE_MARKER.fullmatch(line) or FENCE.match(line) or
                (not code and HEADING.fullmatch(line)) or separator(line)):
            continue
        if cells(line) and index + 1 < len(lines) and separator(lines[index + 1][0]):
            continue
        line = CRITERION.sub("", SI.sub("", line))
        if normalize(line.strip().strip("`* .-")) in {"n/a", "nao se aplica", "nenhum", "pendente", "na"}:
            continue
        words += len(WORD.findall(line))
        if words >= minimum_words:
            return True
    return False


def spec_sections(text: str, modern: bool) -> tuple[dict[int, str], list[str]]:
    headers = list(headings(text))
    legacy_names = {normalize(name) for name in LEGACY_SECTIONS}
    if not modern and any(normalize(title) in legacy_names - {"modelagem de dados"} for _, title, _ in headers):
        found = {normalize(title): body for _, title, body in headers}
        errors = []
        for title in LEGACY_SECTIONS:
            body = found.get(normalize(title))
            if body is None:
                errors.append(f"spec.md: seção obrigatória ausente: {title}")
            elif not has_content(body):
                errors.append(f"spec.md: seção sem conteúdo substantivo: {title}")
        return {}, errors

    blocks: dict[int, str] = {}
    errors = []
    canonical_level = min((level for level, title, _ in headers
                           if NUMBERED.match(title) or any(normalize(title) in map(normalize, aliases)
                                                          for aliases in SECTIONS)),
                          default=2)
    last_number = 0
    for level, title, body in headers:
        if level != (2 if modern else canonical_level):
            continue
        numbered = NUMBERED.match(title)
        number = int(numbered[1]) if numbered else 0
        name = normalize(numbered[2] if numbered else title)
        named = next((n for n, aliases in enumerate(SECTIONS, 1)
                      if name in map(normalize, aliases)), 0)
        if modern:
            if not (1 <= number <= len(SECTIONS)):
                continue
            if name != normalize(SECTIONS[number - 1][0]):
                errors.append(f"spec.md: título inválido na seção {number}; use {SECTIONS[number - 1][0]}")
            if number < last_number:
                errors.append(f"spec.md: seção {number} fora de ordem")
            last_number = number
        elif not named and not (1 <= number <= len(SECTIONS)):
            continue
        elif not named and not numbered:
            continue
        if not modern:
            number = named or number
        if number in blocks:
            errors.append(f"spec.md: seção {number} duplicada")
        blocks[number] = body

    for number, aliases in enumerate(SECTIONS, 1):
        if number not in blocks:
            errors.append(f"spec.md: seção obrigatória ausente: {number}. {aliases[0]}")
        elif not has_content(blocks[number]):
            errors.append(f"spec.md: seção sem conteúdo substantivo: {number}. {aliases[0]}")
    return blocks, errors


def step_fields(body: str) -> dict[str, list[str]]:
    """Read multiline SI fields; comments and code examples do not publish a field."""
    fields: dict[str, list[str]] = {}
    active = None
    for line, code in markdown_lines(body):
        if code:
            continue
        match = re.match(
            r"^[ \t]*(?:[-*][ \t]+)?\*{0,2}(Tipo|Depende de|Ações|Testes|Critérios)"
            r"\*{0,2}:\*{0,2}[ \t]*(.*)$", line, re.I,
        )
        if match:
            active = normalize(match[1])
            fields.setdefault(active, []).append(match[2])
        elif active:
            fields[active].append(line)
    return fields


def plan_steps(text: str, modern: bool) -> tuple[list[str], list[str]]:
    headers = [(title, body) for _, title, body in headings(text)
               if SI.search(title) or (not modern and OLD_STEP.search(title))]
    if not headers and not modern:
        # Older plans also use a numbered Markdown list instead of headings.
        headers = []
        for line, code in markdown_lines(text):
            if code:
                continue
            if re.match(r"^\s*(?:[-*+]\s+(?:\[[ xX]\]\s+)?|\d+\.\s+)", line):
                marker = SI.search(line) or OLD_STEP.search(line)
                if marker:
                    remainder = line[marker.end():].lstrip(" -*`:.")
                    headers.append((marker[0], remainder))

    if not headers:
        return [], ["plan.md: nenhum passo verificável; use títulos como ### SI01.1 — ..."]

    errors = []
    seen = set()
    bodies = []
    for title, body in headers:
        marker = SI.search(title) or OLD_STEP.search(title)
        identifier = marker[0].upper()
        if identifier in seen:
            errors.append(f"plan.md: passo duplicado: {identifier}")
        seen.add(identifier)
        if not has_content(body):
            errors.append(f"plan.md: passo sem ação ou teste descrito: {identifier}")
        if modern:
            fields = step_fields(body)
            for label in ("Ações", "Testes"):
                if not has_content("\n".join(fields.get(normalize(label), [])), minimum_words=2):
                    errors.append(f"plan.md: passo {identifier} sem {label.lower()} verificáveis")
        bodies.append(body)
    return bodies, errors


def criterion_rows(text: str, sections: set[str]) -> set[str]:
    ids = set()
    for level, title, body in headings(text):
        if level != 2 or normalize(title) not in sections:
            continue
        for line, code in markdown_lines(body):
            row = cells(line)
            if not code and row and CRITERION.fullmatch(row[0].strip("`*")):
                ids.add(row[0].strip("`*"))
    return ids


def read_project_file(root: Path, relative: Path) -> str:
    path = root / relative
    if not path.resolve().is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f"fonte inválida ou ausente: {relative.as_posix()}")
    return path.read_text(encoding="utf-8")


def expected_criteria(fields: dict[str, str], root: Path) -> tuple[set[str], list[str]]:
    source = fields.get("prd_source", "")
    match = SOURCE.fullmatch(source)
    if not match or match[1] != fields.get("feature"):
        return set(), ["spec.md: prd_source deve apontar para arquivo funcional da feature em docs/prd/functional"]
    errors = []
    try:
        text = read_project_file(root, Path(source))
        criteria = criterion_rows(text, {"criterios de aceite", "seguranca"})
        if not any(identifier.startswith(match[1] + "-AC") for identifier in criteria):
            errors.append("PRD: nenhum critério funcional estável na tabela da feature")
        foreign = sorted(identifier for identifier in criteria if not identifier.startswith(match[1] + "-"))
        if foreign:
            errors.append("PRD: critérios de outra feature: " + ", ".join(foreign))
        references = set()
        for line, code in markdown_lines(text):
            if not code and re.match(r"^\s*>?\s*(?:[-*]\s+)?\**(?:Conforms to|NFRs aplicáveis|Requisitos não funcionais relacionados)\**\s*:", line, re.I):
                references.update(NFR_REF.findall(line))
        for nfr in sorted(references):
            directory = Path("docs/prd/non-functional")
            candidates = [path.name for path in (root / directory).glob(f"{nfr}-*.md")
                          if NFR_FILE.fullmatch(path.name)]
            if len(candidates) != 1:
                errors.append(f"PRD: esperado um arquivo de origem para {nfr}")
                continue
            nfr_text = read_project_file(root, directory / candidates[0])
            nfr_criteria = {identifier for identifier in criterion_rows(nfr_text, {"criterios de aceite"})
                            if identifier.startswith(nfr + "-")}
            if not nfr_criteria:
                errors.append(f"PRD: {nfr} não declara critérios estáveis em tabela")
            criteria.update(nfr_criteria)
    except (OSError, ValueError) as error:
        return set(), errors + [f"PRD: {error}"]
    return criteria, errors


def test_matrix(text: str) -> tuple[set[str], list[str]]:
    lines = list(markdown_lines(text))
    found = set()
    errors = []
    wanted = ["criterio", "teste", "evidencia esperada"]
    start = next((i for i, (line, code) in enumerate(lines)
                  if not code and [normalize(c) for c in cells(line)] == wanted), None)
    if start is None or start + 1 == len(lines) or not separator(lines[start + 1][0]):
        return found, ["spec.md: tabela de testes ausente; use Critério | Teste | Evidência esperada"]
    for line, code in lines[start + 2:]:
        row = cells(line)
        if code or not row:
            break
        if len(row) != len(wanted) or not CRITERION.fullmatch(row[0].strip("`*")):
            errors.append("spec.md: cada linha da matriz de testes requer um ID estável e três colunas")
            continue
        identifier = row[0].strip("`*")
        if identifier in found:
            errors.append(f"spec.md: critério duplicado na matriz de testes: {identifier}")
        if not all(has_content(cell, minimum_words=2) for cell in row[1:]):
            errors.append(f"spec.md: teste ou evidência sem conteúdo verificável: {identifier}")
        found.add(identifier)
    if not found:
        errors.append("spec.md: matriz de testes sem critérios")
    return found, errors


def contract_errors(text: str, expected: set[str]) -> list[str]:
    errors = []
    sections = {normalize(title): content for level, title, content in headings(text) if level == 2}
    for title in ("Pré-requisitos", "Itens", "Cobertura"):
        if not has_content(sections.get(normalize(title), "")):
            errors.append(f"contract.md: seção obrigatória sem conteúdo: {title}")
    covered = set()
    seen = set()
    items_text = "\n".join(line for line, code in markdown_lines(sections.get("itens", "")) if not code)
    for item in ITEM.finditer(items_text):
        name, priority, traces, body = item.groups()
        if name in seen:
            errors.append(f"contract.md: ID de item duplicado: {name}")
        seen.add(name)
        ids = set(CRITERION.findall(traces))
        if not ids or ids - expected:
            errors.append(f"contract.md: rastreio inválido no item {name}")
        if not any(separator in body for separator in (" -> ", " → ")) or not has_content(body):
            errors.append(f"contract.md: descreva operação e resultado observável no item {name}")
        if priority.upper() == "P0D":
            covered.update(ids)
    for identifier in sorted(expected - covered):
        errors.append(f"contract.md: critério sem cobertura P0D: {identifier}")
    return errors


def validate_structure(spec_text: str, plan_text: str | None, contract_text: str | None,
                       project_root: Path, *, require_template: bool = False) -> list[str]:
    fields, spec = split_document(spec_text)
    modern = "spec_template" in fields
    blocks, errors = spec_sections(spec, modern)
    if require_template and not modern:
        errors.append("spec.md: falta spec_template: 1 no frontmatter")
    bodies = []
    if plan_text is not None:
        _, plan = split_document(plan_text)
        bodies, issues = plan_steps(plan, modern)
        errors.extend(issues)
    if not modern:
        return errors

    if fields["spec_template"] != "1":
        errors.append("spec.md: versão de template não suportada; use spec_template: 1")
    if fields.get("ceremony") not in {"lean", "full"}:
        errors.append("spec.md: ceremony deve ser lean ou full")
    if not re.fullmatch(r"F\d+|FR-\d{3,}", fields.get("feature", "")):
        errors.append("spec.md: feature deve ser um ID funcional do PRD")
    for filename, text in (("spec.md", spec), ("plan.md", plan_text or ""), ("contract.md", contract_text or "")):
        if EMPTY_PLACEHOLDER.search(COMMENT.sub("", text)) or "{{" in text:
            errors.append(f"{filename}: marcador de preenchimento pendente")
    expected, issues = expected_criteria(fields, project_root)
    errors.extend(issues)
    found, issues = test_matrix(blocks.get(7, ""))
    errors.extend(issues)
    errors.extend(f"spec.md: critério do PRD sem teste e evidência: {identifier}" for identifier in sorted(expected - found))
    errors.extend(f"spec.md: critério sem origem no PRD: {identifier}" for identifier in sorted(found - expected))
    if plan_text is None:
        errors.append("plan.md: o template exige um plano")
    traced = {identifier for body in bodies for line, code in markdown_lines(body)
              if not code and not HEADING.fullmatch(line) for identifier in CRITERION.findall(line)}
    errors.extend(f"plan.md: critério sem passo de implementação: {identifier}" for identifier in sorted(expected - traced))
    declared = {identifier for body in bodies
                for line in step_fields(body).get("criterios", [])
                for identifier in CRITERION.findall(line)}
    errors.extend(f"plan.md: critério sem origem no PRD: {identifier}" for identifier in sorted(declared - expected))
    if fields.get("ceremony") == "full":
        if contract_text is None:
            errors.append("contract.md: obrigatório para ceremony: full")
        else:
            errors.extend(contract_errors(contract_text, expected))
    elif contract_text is not None:
        errors.append("contract.md: use ceremony: full para um contrato de avaliação separado")
    return errors
