#!/usr/bin/env python3
"""Render/validate the mandatory PR v1 template and exact evaluation trace, without publishing."""
from __future__ import annotations

import argparse
import importlib.util
from html import escape, unescape
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import parse_qsl, urlsplit


SKILL = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("evaluation_manifest", SKILL.parent / "sdd-evaluate/scripts/evaluation_manifest.py")
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)
START, END = "<!-- minibrain:evaluation:start -->", "<!-- minibrain:evaluation:end -->"
VERSION = "<!-- minibrain:pr-template:v1 -->"


def cell(value):
    return escape(str(value), quote=False).replace("`", "&#96;").replace("|", "\\|").replace("\r", " ").replace("\n", " ").strip()


def proof_summary(row):
    return "; ".join(f"`{cell(record['path'])}` (SHA-256 `{record['sha256']}`)" for record in row["evidence"]) or "Sem prova de execução"


def observation_summary(row):
    return row["observed"] + ("; " + row["reason"] if row.get("reason") else "")


def trace(data):
    lines = [f"Revisão avaliada: `{data['revision']}`. Avaliação automática: **{data['run_status']}**."]
    if data["run_status"] == "aborted":
        lines += ["", "Interrupção: " + cell(data["interruption"])]
    labels = {"passed": "passou", "failed": "falhou", "not-run": "não executado", "blocked": "bloqueado"}
    for feature in data["features"]:
        lines += ["", f"### {cell(feature['id'])} — {cell(feature['title'])}", "", cell(feature["scope"]), "",
                  f"Fonte de aceite: `{cell(feature['acceptance_source']['path'])}`.", "",
                  "| Critério | Teste | Resultado | Observação / pendência | Evidência |",
                  "| --- | --- | --- | --- | --- |"]
        for row in feature["results"]:
            # Only portable artifact names and digests; never embed local evidence contents/absolute paths.
            lines.append("| " + " | ".join([cell(value) for value in [row["criterion"], row["test"], labels[row["status"]], observation_summary(row)]] + [proof_summary(row)]) + " |")
        supplemental = [check for check in data.get("supplemental_results", []) if check["feature"] == feature["id"]]
        if supplemental:
            lines += ["", "Verificações suplementares de risco (integram o resultado automático):", "",
                      "| Verificação | Resultado | Observação / pendência | Classificação | Evidência |",
                      "| --- | --- | --- | --- | --- |"]
            for check in supplemental:
                classification = "; ".join(check[key] for key in ("severity", "domain") if check.get(key))
                if check.get("requires_human_decision"):
                    classification += ("; " if classification else "") + "requer decisão humana"
                lines.append("| " + " | ".join([cell(value) for value in [check["id"], labels[check["status"]], observation_summary(check), classification or "Sem classificação adicional"]] + [proof_summary(check)]) + " |")
        human = feature["human"]
        lines += ["", f"Aceite humano: **{human['status']}**" + (" — " + cell(human["reason"]) if human.get("reason") else "") + "."]
        if human.get("decision_evidence"):
            record = human["decision_evidence"]
            lines += [f"Decisão informada pelo humano: `{cell(record['path'])}` (SHA-256 `{record['sha256']}`)."]
    return "\n".join(lines)


def validate_body(body, data):
    evaluation.require(body.startswith(VERSION), "Versão do template ausente")
    evaluation.require(not re.search(r"\{\{.*?\}\}", body, re.S), "Template ainda contém campos não preenchidos")
    template = (SKILL / "templates/pull-request.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## .+$", template, re.M)
    evaluation.require(re.findall(r"^## .+$", body, re.M) == headings, "Seções obrigatórias ausentes ou alteradas")
    for heading in headings:
        evaluation.require(heading + "\n" in body, "Seção obrigatória sem conteúdo")
        section = body.split(heading + "\n", 1)[1].split("\n## ", 1)[0]
        visible = re.sub(r"<!--.*?-->", "", section, flags=re.S).strip()
        evaluation.require(len(visible) >= 12 and re.sub(r"\W", "", visible).lower() not in {"na", "n/a", "todo", "pendente"}, "Seção vazia ou sem informação revisável")
    evaluation.require(body.count(START) == body.count(END) == 1, "Matriz de avaliação ausente ou repetida")
    remainder = body.replace(VERSION, "", 1).replace(START, "", 1).replace(END, "", 1)
    evaluation.require("<!--" not in remainder and "-->" not in remainder,
                       "Comentários adicionais podem ocultar a matriz obrigatória")
    evaluation.require(not re.search(r"</?[A-Za-z][A-Za-z0-9-]*(?:\s[^>]*|/?)>", remainder),
                       "HTML livre pode ocultar a matriz; use Markdown nas seções do PR")
    actual = body.split(START, 1)[1].split(END, 1)[0].strip()
    evaluation.require(actual == trace(data), "Matriz diverge da avaliação: resultados omitidos ou alterados")
    validate_public_text(body)


def validate_public_text(body):
    for match in re.finditer(r"https?://[^\s<>)]*", body, flags=re.I):
        try:
            url = urlsplit(unescape(match[0]))
        except ValueError:
            raise ValueError("URL inválida; confira o link público sem incluir credenciais") from None
        evaluation.require(url.username is None and url.password is None,
                           "URL contém credenciais; remova os dados de autenticação")
        sensitive = {"token", "access_token", "refresh_token", "id_token", "api_key", "apikey",
                     "key", "password", "passwd", "secret", "client_secret", "authorization",
                     "cookie", "signature", "x-amz-signature", "x-goog-signature"}
        evaluation.require(not any(key.lower() in sensitive for key, _ in parse_qsl(url.query) + parse_qsl(url.fragment)),
                           "URL contém parâmetro de autenticação ou segredo")
    without_urls = re.sub(r"https?://[^\s<>)]*", "", body, flags=re.I)
    # Explicit HTTP/route notation identifies legitimate URL paths. Other absolute
    # multi-component/file-like paths and UNC shares are local-path candidates.
    without_routes = re.sub(r"\b(?:GET|POST|PUT|PATCH|DELETE|OPTIONS|HEAD|endpoint|rota|route)\s+`?/[^\s`<>]*",
                            "", without_urls, flags=re.I)
    without_routes = re.sub(r"(?<![\w:/])/api(?:/[^\s`<>]*)?\b", "", without_routes, flags=re.I)
    absolute_path = (r"(?:file://|[A-Za-z]:[\\/]|\\\\[^\\\s]+\\|//[^/\s]+/"
                     r"|(?<![\w:/])/(?:[^\s/`<>]+/)+[^\s`<>]*"
                     r"|(?<![\w:/])/[^\s/`<>]+\.[A-Za-z0-9]{1,10}\b)")
    evaluation.require(not re.search(absolute_path, without_routes, re.I), "Corpo contém possível caminho absoluto local ou UNC; use links públicos ou referência portátil")
    evaluation.require(not re.search(r"(?i)(?:co-authored-by|(?:generated (?:with|by)|gerad[oa] (?:por|com)) (?:ia|ai|claude|codex|copilot|chatgpt|gpt|anthropic|openai)\b|🤖)", body), "Autoria deve ser única, sem coautores ou atribuição de IA")
    evaluation.require(not re.search(r"(?:\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(?i:authorization:\s*bearer)\s+\S+|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,})", body), "Corpo contém possível segredo")


    # Candidate credential assignments are rejected before publishing, including
    # JSON, shell-style variables and sanitized evidence copied into a PR.
    assignments = re.finditer(
        r"(?i)(?<![\w])['\"]?[a-z0-9_-]*(?:password|passwd|secret|api[_-]?key|token|access[_-]?key(?:[_-]?id)?)"
        r"['\"]?\s*[:=]\s*['\"]?([^\s'\"`,;}]+)", body)
    placeholders = {"redacted", "suprimido", "omitido", "null", "none", "changeme", "example"}
    for assignment in assignments:
        value = unescape(assignment[1])
        placeholder = (value.lower() in placeholders or value.startswith(("<", "$", "["))
                       or set(value) <= {"*"})
        evaluation.require(placeholder, "Corpo contém possível credencial atribuída; suprima o valor")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    evaluation.arguments(parser)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--body", type=Path, help="corpo preenchido, salvo fora do repositório")
    group.add_argument("--render", action="store_true", help="imprimir rascunho v1 com a matriz; preencher as demais seções externamente")
    args = parser.parse_args()
    try:
        data = evaluation.load_manifest(args.manifest, args.root, args.feature, ready=args.ready)
        if args.render:
            template = (SKILL / "templates/pull-request.md").read_text(encoding="utf-8")
            matrix = trace(data)
            validate_public_text(matrix)
            print(template.split(START)[0] + START + "\n" + matrix + "\n" + END + template.split(END)[1], end="")
            return 0
        body_path = evaluation.safe_input_path(args.body, "Corpo do PR")
        evaluation.require(not body_path.is_relative_to(args.root.resolve()), "Corpo de trabalho deve ficar fora do repositório")
        validate_body(body_path.read_text(encoding="utf-8"), data)
    except (ValueError, OSError, TypeError, KeyError, subprocess.SubprocessError) as error:
        # Validation messages are fixed strings; do not expose evidence or filesystem exceptions.
        message = str(error) if type(error) is ValueError else "Entrada inválida ou indisponível"
        print(json.dumps({"valid": False, "error": message}, ensure_ascii=False))
        return 1
    print(json.dumps({"valid": True, "template_version": 1, "run_status": data["run_status"], "features": args.feature}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
