#!/bin/sh
set -eu
case "${1:-prod}" in
  prod)
    export NIMBUS_API_URL="${NIMBUS_API_URL:-http://127.0.0.1:8000}"
    export NIMBUS_SISTEMAS_URL="${NIMBUS_SISTEMAS_URL:-http://127.0.0.1:8100}"
    export NIMBUS_PORT="${NIMBUS_PORT:-8080}"
    export NIMBUS_BIND="${NIMBUS_BIND:-0.0.0.0}"
    for url in "$NIMBUS_API_URL" "$NIMBUS_SISTEMAS_URL"; do
      if ! printf '%s\n' "$url" | awk -F: 'NR==1 && /^http:\/\/[A-Za-z0-9][A-Za-z0-9.-]*:[0-9]+$/ && $3>0 && $3<=65535 {ok=1} END{exit !(NR==1 && ok)}'; then
        echo "Defina uma origem HTTP com host e porta para cada serviço." >&2
        exit 2
      fi
    done
    case "$NIMBUS_BIND" in 127.0.0.1|0.0.0.0) ;; *) exit 2 ;; esac
    case "$NIMBUS_PORT" in *[!0-9]*|"") exit 2 ;; esac
    [ "$NIMBUS_PORT" -gt 0 ] && [ "$NIMBUS_PORT" -le 65535 ] || exit 2
    envsubst '${NIMBUS_API_URL} ${NIMBUS_SISTEMAS_URL} ${NIMBUS_PORT} ${NIMBUS_BIND}' \
      < /etc/nginx/nimbus.conf.template > /etc/nginx/conf.d/default.conf
    exec nginx -g 'daemon off;'
    ;;
  gates) exec npm run checks ;;
  *) echo 'Use prod ou gates.' >&2; exit 2 ;;
esac
