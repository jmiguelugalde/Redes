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

mkdir -p evidencias-runtime
result_file="evidencias-runtime/mysqlslap-$(date +%Y%m%d-%H%M%S).txt"

echo "Preparando mysqlslap para ARM64..."
docker compose --profile tests build benchmark >/dev/null

original_limit="$(docker compose exec -T mysql sh -c 'mysql --batch --skip-column-names -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SELECT @@GLOBAL.max_connections"' | tr -d '\r')"

restore_limit() {
  docker compose exec -T mysql sh -c \
    'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SET GLOBAL max_connections = '"$original_limit"'" >/dev/null'
}

trap restore_limit EXIT INT TERM

docker compose exec -T mysql sh -c \
  'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "SET GLOBAL max_connections = '"$test_limit"'" >/dev/null'

echo "Limite original: ${original_limit}; limite temporal: ${test_limit}."
echo "mysqlslap intentara ${concurrency} conexiones concurrentes durante ${hold_seconds} segundos."
echo "Los rechazos 'Too many connections' son el resultado controlado esperado."

set +e
output="$(docker compose --profile tests run --rm --no-deps benchmark \
  'MYSQL_PWD="$MYSQL_PASSWORD" mysqlslap --host=mysql --port=3306 --user="$MYSQL_USER" --create-schema="$MYSQL_DATABASE" --concurrency='"$concurrency"' --iterations=1 --number-of-queries='"$concurrency"' --query="SELECT SLEEP('"$hold_seconds"') /* monitor-linux-mysqlslap */"' 2>&1)"
result=$?
set -e

printf '%s\n' "$output" | tee "$result_file"
rejected="$(printf '%s\n' "$output" | grep -c 'Too many connections' || true)"

trap - EXIT INT TERM
restore_limit

echo
echo "mysqlslap finalizo con codigo ${result}; rechazos detectados: ${rejected}."
echo "El limite original fue restaurado a ${original_limit}."
echo "Resultado guardado localmente en ${result_file} (excluido de Git)."

if (( rejected < 1 )); then
  echo "No se detecto saturacion; repita con una concurrencia mayor o un limite menor." >&2
  exit 1
fi

echo "Espere entre 30 y 60 segundos y consulte en Loki:"
echo '{service="mysql", log_source=~"error|slow-query"}'
