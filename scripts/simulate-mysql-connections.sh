#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

concurrency="${1:-70}"
hold_seconds="${2:-12}"
test_limit="${3:-40}"

if ! [[ "$concurrency" =~ ^[0-9]+$ ]] || (( concurrency < 50 || concurrency > 100 )); then
  echo "Use una concurrencia controlada entre 50 y 100 conexiones." >&2
  exit 1
fi

if ! [[ "$hold_seconds" =~ ^[0-9]+$ ]] || (( hold_seconds < 5 || hold_seconds > 30 )); then
  echo "Use una duracion por consulta entre 5 y 30 segundos." >&2
  exit 1
fi

if ! [[ "$test_limit" =~ ^[0-9]+$ ]] || (( test_limit < 20 || test_limit >= concurrency )); then
  echo "El limite temporal debe ser un entero entre 20 y la concurrencia seleccionada." >&2
  exit 1
fi

original_limit="$(docker compose exec -T mysql sh -c 'mysql --batch --skip-column-names -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SELECT @@GLOBAL.max_connections"' | tr -d '\r')"

restore_limit() {
  docker compose exec -T mysql sh -c \
    'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SET GLOBAL max_connections = '"$original_limit"'"' >/dev/null
}

trap restore_limit EXIT INT TERM

docker compose exec -T mysql sh -c \
  'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SET GLOBAL max_connections = '"$test_limit"'"' >/dev/null

echo "Limite original: ${original_limit}; limite temporal de prueba: ${test_limit}."
echo "Intentando ${concurrency} conexiones concurrentes durante ${hold_seconds} segundos..."
echo "Los rechazos por 'Too many connections' son el resultado esperado."

set +e
docker compose exec -T mysql sh -c \
  'error_file=/tmp/monitor-linux-connections.err; : > "$error_file"; i=1; while [ "$i" -le '"$concurrency"' ]; do mysql --host=127.0.0.1 --user="$MYSQL_USER" --password="$MYSQL_PASSWORD" "$MYSQL_DATABASE" -e "SELECT SLEEP('"$hold_seconds"') /* monitor-linux-connection-test */" >/dev/null 2>>"$error_file" & i=$((i + 1)); done; wait || true; rejected=$(grep -c "Too many connections" "$error_file" || true); echo "Conexiones rechazadas detectadas por el cliente: $rejected"; tail -n 12 "$error_file"'
result=$?
set -e

trap - EXIT INT TERM
restore_limit

echo
if (( result == 0 )); then
  echo "Generacion concurrente finalizada y limite original restaurado a ${original_limit}."
else
  echo "El generador devolvio codigo ${result}; revise los errores mostrados."
fi
echo "Espere entre 30 y 60 segundos para que los eventos lleguen a Loki."
echo "En Grafana > Explore > Loki ejecute:"
echo '{service="mysql", log_source=~"error|slow-query"}'
echo "Luego ejecute manualmente el flujo avanzado de N8N y conserve la salida de Groq."
