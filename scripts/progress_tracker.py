#!/usr/bin/env python3
"""Progress Tracker determinístico do MiniBrain.

Mantém um registro auxiliar próprio de SIs, externo ao checkout e separado
do estado detalhado de implementação e de suas provas:
- Registra início de SI: preflight, status IN_PROGRESS
- Registra conclusão de SI: arquivos tocados, testes executados, status DONE
- Registra incremento do contador de circuit breaker (3-fixes)
- Gera sumário mecânico; um status não comprova a implementação ou o aceite

Uso:
    python3 progress_tracker.py --file <path/to/.progress.md> --action <start|finish|fail|status> --si <SI1.1>
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile
from pathlib import Path


def load_progress(path: Path) -> dict:
    if not path.is_file():
        return {"current_si": None, "sis": {}, "retries": 0}
    content = path.read_text(encoding="utf-8")
    if not content.startswith("# Execution Progress Tracker\n"):
        raise ValueError("O destino existente não é um registro deste tracker; arquivo preservado.")
    sis = {}
    current_si = None
    retries = 0

    for line in content.splitlines():
        m_si = re.search(r"###\s+(SI\d+\.\d+)\s+\[(.*?)\]", line)
        if m_si:
            si_id, status = m_si.group(1), m_si.group(2)
            sis[si_id] = {"status": status}
            if status == "IN_PROGRESS":
                current_si = si_id
        m_ret = re.search(r"Retries:\s+(\d+)", line)
        if m_ret:
            retries = int(m_ret.group(1))

    return {"current_si": current_si, "sis": sis, "retries": retries}


def save_progress(path: Path, data: dict):
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Execution Progress Tracker",
        f"Updated: {now}",
        f"Retries: {data.get('retries', 0)}",
        "",
        "## Steps",
    ]
    for si_id, info in sorted(data.get("sis", {}).items()):
        status = info.get("status", "PENDING")
        lines.append(f"### {si_id} [{status}]")
        if "details" in info:
            lines.append(f"- {info['details']}")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".implement-state-", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write("\n".join(lines) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def external_destination(raw: str) -> Path:
    lexical = Path(raw).absolute()
    path = lexical.resolve()
    for candidate in (lexical, path):
        if any(
            part.casefold() in {"vault", ".vault", ".netrc", "soul.md", "memory.md", "id_rsa", "id_ed25519"}
            or part.casefold().startswith(".env")
            or part.casefold().endswith((".pem", ".key"))
            for part in candidate.parts
        ):
            raise ValueError("Destino protegido não pode conter estado de execução.")
    if path.is_relative_to(Path.cwd().resolve()):
        raise ValueError("Escolha um arquivo de estado fora do checkout atual.")
    if any((parent / ".git").exists() for parent in path.parents):
        raise ValueError("O estado de execução deve ficar fora de repositórios Git.")
    if not path.parent.is_dir():
        raise ValueError("Use um diretório externo já disponível para a execução.")
    return path


def main():
    parser = argparse.ArgumentParser(description="Deterministic Progress Tracker.")
    parser.add_argument("--file", required=True, help="Arquivo de estado no diretório externo da execução")
    parser.add_argument("--action", choices=["start", "finish", "fail", "status"], required=True)
    parser.add_argument("--si", help="Step Implementation ID (e.g. SI1.1)")
    parser.add_argument("--details", default="", help="Execution notes")
    args = parser.parse_args()

    try:
        prog_path = external_destination(args.file)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    try:
        data = load_progress(prog_path)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    if args.action == "status":
        print(json.dumps(data, indent=2))
        sys.exit(0)

    if not args.si:
        print("Erro: --si é obrigatório para ações de mutação", file=sys.stderr)
        sys.exit(1)

    si_id = args.si
    if si_id not in data["sis"]:
        data["sis"][si_id] = {}

    if args.action == "start":
        data["current_si"] = si_id
        data["sis"][si_id]["status"] = "IN_PROGRESS"
        data["sis"][si_id]["details"] = f"Iniciado em {datetime.datetime.now().isoformat()}"
    elif args.action == "finish":
        data["current_si"] = None
        data["sis"][si_id]["status"] = "DONE"
        data["sis"][si_id]["details"] = args.details or "Concluído com sucesso"
        data["retries"] = 0
    elif args.action == "fail":
        data["sis"][si_id]["status"] = "FAILED"
        data["sis"][si_id]["details"] = args.details or "Falhou"
        data["retries"] = data.get("retries", 0) + 1
        if data["retries"] >= 3:
            print(f"[CIRCUIT_BREAKER_TRIGGERED] SI {si_id} falhou 3 vezes consecutivas!", file=sys.stderr)
            save_progress(prog_path, data)
            sys.exit(2)

    save_progress(prog_path, data)
    print(f"[OK] Progresso atualizado para {si_id}: {args.action.upper()} (Retries={data['retries']})")


if __name__ == "__main__":
    main()
