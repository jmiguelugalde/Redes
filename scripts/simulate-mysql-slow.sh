#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

queries="${1:-24}"
concurrency="${2:-12}"

if ! [[ "$queries" =~ ^[0-9]+$ ]] || (( queries < 10 )); then
  echo "El numero de consultas debe ser un entero mayor o igual a 10." >&2
  exit 1
fi

if ! [[ "$concurrency" =~ ^[0-9]+$ ]] || (( concurrency < 1 || concurrency > queries )); then
  echo "La concurrencia debe estar entre 1 y la cantidad de consultas." >&2
  exit 1
fi

echo "Preparando mysqlslap para ARM64..."
docker compose --profile tests build benchmark >/dev/null

echo "Generando ${queries} consultas lentas con concurrencia ${concurrency}..."
docker compose --profile tests run --rm --no-deps benchmark \
  'MYSQL_PWD="$MYSQL_PASSWORD" mysqlslap --host=mysql --port=3306 --user="$MYSQL_USER" --create-schema="$MYSQL_DATABASE" --concurrency='"$concurrency"' --iterations=1 --number-of-queries='"$queries"' --query="SELECT SLEEP(3) /* monitor-linux-slow-test */"'

echo
echo "Prueba formal terminada con mysqlslap. Espere entre 30 y 60 segundos."
echo "En Grafana > Explore > Loki ejecute:"
echo '{service="mysql", log_source="slow-query"}'
