#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/ports.sh
if [[ $# -ne 0 ]]; then
  printf 'Uso: %s (preserva os volumes do ambiente local)\n' "$0" >&2
  exit 2
fi
make down
