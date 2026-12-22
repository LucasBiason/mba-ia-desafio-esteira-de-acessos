#!/usr/bin/env python3
"""Validate spec.md and its implementation plan using the sdd-spec validator."""

import argparse
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--require-template", action="store_true")
    args = parser.parse_args()

    location = next((root / ".harness/skills/sdd-spec/scripts"
                     for root in Path(__file__).resolve().parents
                     if (root / ".harness/skills/sdd-spec/scripts/lint_spec.py").is_file()), None)
    if location is None:
        parser.exit(2, "Validador ausente. Atualize a skill sdd-spec.\n")
    sys.path.insert(0, str(location))
    from lint_spec import lint_files

    errors, warnings = lint_files(args.spec, args.plan, strict=args.strict,
                                  project_root=args.project_root, require_plan=False,
                                  require_template=args.require_template)
    for issue in warnings:
        print(f"[AVISO] {issue}")
    for issue in errors:
        print(f"[ERRO] {issue}", file=sys.stderr)
    if not errors:
        print("[OK] Validação estrutural da spec concluída.")
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
