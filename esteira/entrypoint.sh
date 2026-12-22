#!/bin/sh
set -eu
if [ "$#" -gt 0 ]; then
    exec "$@"
fi
exec uvicorn esteira.api:app --host 0.0.0.0 --port 8000
