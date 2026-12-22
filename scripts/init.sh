#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
source scripts/ports.sh

case "${1:-setup}" in
  setup)
    uv sync --locked
    npm ci --prefix frontend
    npm ci --prefix tests/e2e
    current_hooks=$(git config --get core.hooksPath || true)
    if [[ -z "$current_hooks" && ! -e "$(git rev-parse --git-path hooks/pre-commit)" ]]; then
      git config --local core.hooksPath .harness/hooks
    elif [[ "$current_hooks" != .harness/hooks ]]; then
      printf '[setup] Hook existente preservado. Integre .harness/hooks/pre-commit ao hook local.\n' >&2
    fi
    ;;
  up) make up ;;
  health)
    curl --fail --silent --show-error --max-time 5 "http://127.0.0.1:$BACKEND_PORT/openapi.json" >/dev/null
    curl --fail --silent --show-error --max-time 5 "http://127.0.0.1:$SISTEMAS_PORT/openapi.json" >/dev/null
    curl --fail --silent --show-error --max-time 5 "http://127.0.0.1:$DIRETORIO_PORT/livez" >/dev/null
    curl --fail --silent --show-error --max-time 5 "http://127.0.0.1:$FRONTEND_PORT/livez" >/dev/null
    printf '[health] API, sistemas, gateway MCP e frontend respondem.\n'
    ;;
  *) printf 'Uso: %s [setup|up|health]\n' "$0" >&2; exit 2 ;;
esac
