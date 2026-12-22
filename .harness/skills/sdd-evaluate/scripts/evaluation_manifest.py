#!/usr/bin/env python3
"""Validate external evaluation evidence against the published lean/full acceptance source."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess


CRITERION = re.compile(r"\b(?:FR-?\d+|NFR-?\d+|F\d+)-(?:AC|SEC)\d+\b")
ITEM = re.compile(r"^\s*-\s+\*\*((?:API|UI|E2E)-[A-Z0-9-]+-\d+)\*\*\s*\(([^)]+)\)", re.M)
STATUSES = {"passed", "failed", "not-run", "blocked"}
HUMAN = {"human-pending", "human-pass", "human-fail", "skip human test"}
PRIVATE = {".vault", ".git", ".netrc", "vault", "secrets", "credentials.json", "id_rsa", "id_ed25519"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def protected_path(path: Path) -> bool:
    return any(part.lower() in PRIVATE or part.lower().startswith(".env")
               or part.lower().endswith((".key", ".pem")) for part in path.parts)


def safe_input_path(path: Path, label: str) -> Path:
    # Validate lexical and resolved components before opening any supplied file.
    require(not protected_path(path.absolute()), label + ": caminho protegido")
    resolved = path.resolve()
    require(not protected_path(resolved), label + ": destino protegido")
    return resolved


def relative_file(base: Path, value, label: str) -> Path:
    require(text(value), label + ": caminho relativo obrigatório")
    path = PurePosixPath(value)
    require(not path.is_absolute() and ".." not in path.parts and "\\" not in value
            and ":" not in value, label + ": caminho inválido")
    require(not protected_path(Path(path)), label + ": caminho protegido")
    candidate = base / path
    require(candidate.resolve().is_relative_to(base.resolve()), label + ": fora do diretório permitido")
    safe_input_path(candidate, label)
    require(candidate.is_file(), label + ": arquivo ausente")
    return candidate


def verify_file(base: Path, record, label: str, *, outside: Path | None = None) -> Path:
    require(isinstance(record, dict), label + ": registro inválido")
    path = relative_file(base, record.get("path"), label)
    if outside is not None:
        require(not path.resolve().is_relative_to(outside), label + ": arquivo dentro do repositório consumidor")
    require(re.fullmatch(r"[0-9a-f]{64}", str(record.get("sha256", ""))) is not None,
            label + ": SHA-256 obrigatório")
    require(sha256(path.read_bytes()).hexdigest() == record["sha256"], label + ": conteúdo mudou")
    return path


def verify_revision_file(root: Path, record, revision: str, label: str) -> Path:
    """Bind both current raw bytes and the declared Git blob to the recorded digest."""
    path = verify_file(root, record, label)
    blob = subprocess.run(["git", "cat-file", "blob", revision + ":" + record["path"]],
                          cwd=root, capture_output=True, check=False)
    require(blob.returncode == 0, label + ": arquivo não existe na revisão avaliada")
    require(sha256(blob.stdout).hexdigest() == record["sha256"],
            label + ": hash não corresponde ao blob da revisão avaliada (bytes brutos, incluindo EOL)")
    return path


def validate_result(result, manifest: Path, root: Path) -> str:
    require(isinstance(result, dict), "Resultado inválido")
    status = result.get("status")
    require(status in STATUSES, "Resultado deve ser passed, failed, not-run ou blocked")
    require(text(result.get("observed")), "Resultado sem observação concreta")
    evidence = result.get("evidence")
    require(isinstance(evidence, list), "Lista de evidências obrigatória")
    if status in {"passed", "failed"}:
        require(evidence, "Passou/falhou exige evidência executada, sem dedução documental")
    else:
        require(text(result.get("reason")), "Não executado/bloqueado exige causa e condição de retomada")
    if "reason" in result:
        require(text(result["reason"]), "Motivo deve ser texto não vazio")
    for record in evidence:
        proof = verify_file(manifest.parent, record, "Evidência", outside=root)
        require(proof.stat().st_size > 0, "Arquivo de evidência vazio não comprova execução")
    return status


def acceptance_pairs(source: str, ceremony: str) -> set[tuple[str, str]]:
    """Use the shipped section-7 matrix or each P0D item, preserving original IDs/test text."""
    pairs = set()
    if ceremony == "full":
        for match in ITEM.finditer(source):
            if re.search(r"\bP0D\b", match[2]):
                ids = CRITERION.findall(match[2])
                require(ids, "Contrato: item P0D sem critério publicado")
                pairs.update((criterion, match[1]) for criterion in ids)
    else:
        section = re.search(r"^##\s+7[.\s].*?\n(.*?)(?=^##\s|\Z)", source, re.M | re.S)
        require(section is not None, "Spec lean: seção 7 ausente")
        for line in section[1].splitlines():
            if not line.lstrip().startswith("|"):
                continue
            cells = [cell.strip().strip("`") for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if len(cells) >= 3:
                ids = CRITERION.findall(cells[0])
                for criterion in ids:
                    require(text(cells[1]), "Spec lean: critério sem teste")
                    pairs.add((criterion, cells[1]))
    require(pairs, "Fonte de aceite sem critérios reconhecidos; ajustar a fonte, sem inferir cobertura")
    return pairs


def unique_object(items):
    result = {}
    for key, value in items:
        require(key not in result, "Manifesto com chave JSON repetida")
        result[key] = value
    return result


def load_manifest(manifest: Path, root: Path, features: list[str], *, ready=False) -> dict:
    root = safe_input_path(root, "Raiz do projeto")
    git_root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root,
                              capture_output=True, check=False)
    require(git_root.returncode == 0 and Path(git_root.stdout.decode().strip()).resolve() == root,
            "--root deve apontar para a raiz Git real do projeto consumidor")
    manifest = safe_input_path(manifest, "Manifesto")
    require(not manifest.is_relative_to(root), "Manifesto e evidências devem ficar fora do repositório consumidor")
    data = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    require(isinstance(data, dict) and type(data.get("schema_version")) is int
            and data["schema_version"] == 1, "schema_version deve ser 1")
    require(isinstance(data.get("features"), list) and data["features"], "Avaliação sem features")
    require(features and len(set(features)) == len(features), "Informe cada feature incluída uma vez")
    revision = data.get("revision")
    require(text(revision) and re.fullmatch(r"[a-f0-9]{40,64}", revision), "Revisão Git completa obrigatória")
    ancestry = subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"],
                              cwd=root, capture_output=True, check=False)
    require(ancestry.returncode == 0, "Revisão avaliada não pertence ao histórico atual")
    ids, all_statuses, feature_statuses = [], [], {}
    acceptance_hashes, execution_results = set(), []
    for feature in data["features"]:
        require(isinstance(feature, dict), "Feature inválida")
        fid = feature.get("id")
        require(text(fid) and re.fullmatch(r"(?:FR-\d+|F\d+)", fid), "ID de feature inválido")
        ids.append(fid)
        require(text(feature.get("title")) and text(feature.get("scope")), "Feature sem título ou escopo entregue")
        require(feature.get("ceremony") in {"lean", "full"}, "Cerimônia inválida")
        source = verify_revision_file(root, feature.get("acceptance_source"), revision, "Fonte de aceite")
        acceptance_hashes.add(feature["acceptance_source"]["sha256"])
        require(feature["acceptance_source"]["path"].startswith("docs/specs/")
                and source.name == ("spec.md" if feature["ceremony"] == "lean" else "contract.md"),
                "Fonte de aceite deve ser spec/contract canônico em docs/specs")
        expected = acceptance_pairs(source.read_text(encoding="utf-8"), feature["ceremony"])
        require(any(criterion.startswith((fid + "-AC", fid + "-SEC")) for criterion, _ in expected),
                "Fonte de aceite não contém critérios da feature informada")
        files = feature.get("files")
        require(isinstance(files, list) and files, "Feature sem arquivos de implementação avaliados")
        file_paths = []
        for record in files:
            verify_revision_file(root, record, revision, "Arquivo avaliado")
            file_paths.append(record["path"])
        require(len(set(file_paths)) == len(file_paths), "Arquivo avaliado repetido")
        results = feature.get("results")
        require(isinstance(results, list) and results, "Feature sem resultados por critério")
        feature_statuses[fid] = []
        actual = []
        for result in results:
            require(isinstance(result, dict), "Resultado inválido")
            pair = (result.get("criterion"), result.get("test"))
            require(all(text(value) for value in pair), "Resultado sem critério ou teste")
            actual.append(pair)
            status = validate_result(result, manifest, root)
            execution_results.append(result)
            all_statuses.append(status)
            feature_statuses[fid].append(status)
        require(len(set(actual)) == len(actual), "Resultado critério/teste repetido")
        require(set(actual) == expected, "Cobertura incompleta ou resultado sem vínculo na fonte de aceite")
        human = feature.get("human")
        require(isinstance(human, dict) and human.get("status") in HUMAN, "Gate humano ausente ou inválido")
        require(isinstance(feature.get("runtime"), bool), "Declare se existe superfície de runtime")
        if human["status"] == "skip human test":
            require(not feature["runtime"] and text(human.get("reason")), "Skip humano exige ausência de runtime e motivo")
        if human["status"] in {"human-pass", "human-fail"}:
            decision = verify_file(manifest.parent, human.get("decision_evidence"), "Decisão informada pelo humano", outside=root)
            require(decision.stat().st_size > 0, "Decisão humana sem conteúdo")
    require(len(set(ids)) == len(ids) and set(ids) == set(features), "Features avaliadas diferem das incluídas na entrega")
    supplemental = data.get("supplemental_results", [])
    require(isinstance(supplemental, list), "supplemental_results deve ser uma lista")
    supplemental_ids = set()
    for check in supplemental:
        status = validate_result(check, manifest, root)
        execution_results.append(check)
        fid, check_id = check.get("feature"), check.get("id")
        require(text(fid) and fid in feature_statuses, "Verificação suplementar aponta para feature fora da entrega")
        require(text(check_id) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]*", check_id),
                "Verificação suplementar sem ID estável")
        require((fid, check_id) not in supplemental_ids, "Verificação suplementar repetida na feature")
        supplemental_ids.add((fid, check_id))
        for field in ("severity", "domain"):
            if field in check:
                require(text(check[field]), "Classificação suplementar inválida")
        if "requires_human_decision" in check:
            require(isinstance(check["requires_human_decision"], bool), "Marcador de decisão humana inválido")
        feature_statuses[fid].append(status)
        all_statuses.append(status)
    for result in execution_results:
        if result["status"] in {"passed", "failed"}:
            # A renamed external copy of the acceptance source is still a plan,
            # not observed execution. It may accompany an actual runtime proof.
            # This catches that deterministic substitution, not arbitrary forgery.
            require(any(record["sha256"] not in acceptance_hashes for record in result["evidence"]),
                    "Evidência apenas repete fonte de aceite; exige captura da execução observada")
    for feature in data["features"]:
        automatic_clean = all(status == "passed" for status in feature_statuses[feature["id"]])
        human_status = feature["human"]["status"]
        if human_status in {"human-pass", "human-fail"}:
            require(automatic_clean, "Gate humano só abre após avaliação automática clean, incluindo verificações suplementares")
        if ready:
            require(automatic_clean, "Feature com resultado automático ou suplementar pendente ou falho")
            require(human_status in {"human-pass", "skip human test"}, "Aceite humano pendente ou reprovado")
            if any(check.get("requires_human_decision") for check in supplemental if check["feature"] == feature["id"]):
                require(human_status == "human-pass", "Verificação suplementar exige decisão humana explícita; skip de runtime não substitui essa decisão")
    computed = "pending" if any(s in {"blocked", "not-run"} for s in all_statuses) else "fail" if "failed" in all_statuses else "clean"
    if data.get("run_status") == "aborted":
        require(text(data.get("interruption")) and any(status in {"blocked", "not-run"} for status in all_statuses),
                "Execução aborted exige interrupção e ao menos um caso blocked/not-run com causa e retomada")
    else:
        require(data.get("run_status") == computed, "Status da execução diverge dos resultados por critério")
    if ready:
        require(data["run_status"] == "clean", "Execução não está clean")
    return data


def arguments(parser):
    parser.add_argument("--root", type=Path, required=True, help="raiz Git do projeto consumidor")
    parser.add_argument("--manifest", type=Path, required=True, help="JSON de avaliação fora do projeto")
    parser.add_argument("--feature", action="append", required=True, help="ID realmente incluído; repetir por feature")
    parser.add_argument("--ready", action="store_true", help="exigir todos os critérios e o aceite humano aprovados")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    arguments(parser)
    args = parser.parse_args()
    try:
        data = load_manifest(args.manifest, args.root, args.feature, ready=args.ready)
    except (ValueError, OSError, TypeError, KeyError, subprocess.SubprocessError) as error:
        # Do not print input documents, evidence, sensitive values or local paths.
        message = str(error) if type(error) is ValueError else "Manifesto inválido ou indisponível"
        print(json.dumps({"valid": False, "error": message}, ensure_ascii=False))
        return 1
    print(json.dumps({"valid": True, "run_status": data["run_status"], "features": args.feature}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
