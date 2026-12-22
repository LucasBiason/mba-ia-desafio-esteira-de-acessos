#!/usr/bin/env bash
# Portas publicadas pelo Compose. Para outra cópia, defina as quatro
# portas e COMPOSE_PROJECT_NAME antes de subir o ambiente.
export FRONTEND_PORT="${FRONTEND_PORT:-18086}"
export BACKEND_PORT="${BACKEND_PORT:-8000}"
export SISTEMAS_PORT="${SISTEMAS_PORT:-8100}"
export DIRETORIO_PORT="${DIRETORIO_PORT:-8765}"
