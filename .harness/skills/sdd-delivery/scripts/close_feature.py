#!/usr/bin/env python3
"""Atualiza a entrada de UMA feature no prd_progress.json de forma deterministica e idempotente.

Zero LLM: parser JSON + regras. Consolida o status pos-merge (done/failed) com prova.
- done EXIGE prova (--pr ou pr ja presente): "done sem prova e proibido".
- idempotente: atualiza a feature pelo ID, nunca duplica; preserva os demais campos.

Uso:
  python3 close_feature.py <prd_progress.json> --feature F02 --status done --pr <url>
  python3 close_feature.py <prd_progress.json> --feature F02 --status failed --failure-reason "..."
"""

from __future__ import annotations

import argparse
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ALLOWED = ("pending", "implemented", "done", "failed")


def _now(override: str | None) -> str:
    if override:
        return override
    return datetime.now(timezone.utc).isoformat(timespec="seconds")



def external_destination(path: Path) -> Path:
    lexical = path.absolute()
    resolved = lexical.resolve()
    private = {"vault", ".vault", ".git", ".netrc", "soul.md", "memory.md", "id_rsa", "id_ed25519"}
    for candidate in (lexical, resolved):
        if any(part.casefold() in private or part.casefold().startswith(".env")
               or part.casefold().endswith((".pem", ".key")) for part in candidate.parts):
            raise ValueError("Destino protegido; estado técnico preservado.")
    if resolved.is_relative_to(Path.cwd().resolve()) or any((parent / ".git").exists() for parent in resolved.parents):
        raise ValueError("O estado técnico deve ficar fora de repositórios Git e do diretório de trabalho.")
    if not resolved.is_file():
        raise ValueError("Use apenas um estado técnico externo já existente.")
    return resolved


def close(
    path: Path,
    feature: str,
    status: str,
    pr: str | None,
    failure_reason: str | None,
    now: str,
) -> tuple[int, str, dict]:
    if status not in ALLOWED:
        return 2, f"status invalido: {status} (use {'/'.join(ALLOWED)})", {}
    try:
        path = external_destination(path)
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        message = str(error) if type(error) is ValueError else "Estado técnico inválido; arquivo preservado."
        return 2, message, {}
    except OSError:
        return 2, "Estado técnico indisponível; arquivo preservado.", {}
    if not isinstance(data, dict):
        return 2, "Estado técnico deve ser um objeto JSON; arquivo preservado.", {}

    feats = data.get("features")
    if not isinstance(feats, dict) or feature not in feats:
        return 2, f"feature {feature} ausente em {path.name}", {}

    entry = feats[feature]
    if not isinstance(entry, dict):
        return 2, "Entrada da feature inválida; arquivo preservado.", {}
    effective_pr = pr if pr is not None else entry.get("pr")

    if status == "done" and not effective_pr:
        return 1, f"{feature}: 'done' sem prova (pr). Passe --pr <url|hash>.", {}

    entry["status"] = status
    entry["updated_at"] = now
    if pr is not None:
        entry["pr"] = pr
    if status == "done":
        entry["completed_at"] = now
        entry["failure_reason"] = None
    elif status == "failed":
        entry["failure_reason"] = (
            failure_reason or entry.get("failure_reason") or "sem motivo informado"
        )

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         prefix=".delivery-state-", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        temporary.chmod(path.stat().st_mode & 0o777)
        os.replace(temporary, path)
    except OSError:
        return 2, "Não foi possível atualizar o estado técnico; confira o arquivo externo.", {}
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return 0, f"{feature} -> {status} (updated_at={now})", entry


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Consolida o status de uma feature no prd_progress.json."
    )
    ap.add_argument("progress", help="caminho do prd_progress.json")
    ap.add_argument("--feature", required=True, help="ID da feature (ex.: F02)")
    ap.add_argument("--status", required=True, choices=ALLOWED)
    ap.add_argument(
        "--pr",
        default=None,
        help="link do PR mergeado ou hash do commit (prova do done)",
    )
    ap.add_argument(
        "--failure-reason", default=None, help="motivo textual quando status=failed"
    )
    ap.add_argument(
        "--now",
        default=None,
        help="timestamp ISO override (default: relogio do sistema)",
    )
    ap.add_argument("--json", action="store_true", help="saida estruturada")
    args = ap.parse_args()

    code, msg, entry = close(
        Path(args.progress),
        args.feature,
        args.status,
        args.pr,
        args.failure_reason,
        _now(args.now),
    )
    if args.json:
        print(
            json.dumps(
                {"ok": code == 0, "message": msg, "entry": entry},
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(f"[sdd-delivery] {msg}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
