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

if ! [[ "$concurrency" =~ ^[0-9]+$ ]] || (( concurrency < 1 )); then
  echo "La concurrencia debe ser un entero mayor o igual a 1." >&2
  exit 1
fi

echo "Generando ${queries} consultas lentas controladas con concurrencia ${concurrency}..."
docker compose exec -T mysql sh -c \
  'exec mysqlslap --host=127.0.0.1 --user="$MYSQL_USER" --password="$MYSQL_PASSWORD" --create-schema="$MYSQL_DATABASE" --concurrency='"$concurrency"' --iterations=1 --number-of-queries='"$queries"' --query="SELECT SLEEP(3) /* monitor-linux-slow-test */"'

echo
echo "Prueba terminada. Espere entre 30 y 60 segundos para que Filebeat y Alloy procesen los registros."
echo "En Grafana > Explore > Loki ejecute:"
echo '{service="mysql", log_source="slow-query"}'
echo "Luego ejecute manualmente el flujo avanzado de N8N y conserve la salida de Groq."
