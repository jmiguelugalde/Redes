#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

host_ip="$(awk -F= '/^MONITOR_HOST_IP=/{print $2}' .env 2>/dev/null || true)"
host_ip="${host_ip:-127.0.0.1}"

echo "== Docker Compose =="
docker compose ps

echo
echo "== Nginx =="
curl --fail --silent --show-error "http://${host_ip}/health"

echo
echo "== Prometheus =="
curl --fail --silent --show-error "http://${host_ip}:9090/-/ready"

echo
echo "== Loki =="
if [[ "$(docker inspect --format '{{.State.Status}}' monitor-loki)" != "running" ]]; then
  echo "Loki no esta en ejecucion."
  docker compose logs --tail=20 loki
  exit 1
fi
echo "Loki esta en ejecucion."

echo
echo "== Base de datos =="
docker compose exec -T mysql sh -c \
  'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -Nse "SELECT COUNT(*) FROM monitor_linux.formulas"'

echo
echo "Verificacion finalizada."
