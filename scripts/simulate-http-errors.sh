#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

host_ip="$(awk -F= '/^MONITOR_HOST_IP=/{print $2}' .env)"
requests="${1:-60}"

echo "Generando ${requests} respuestas HTTP 503 controladas..."
for ((i = 1; i <= requests; i++)); do
  curl --silent --output /dev/null "http://${host_ip}/simulate-error" || true
done

echo "Prueba terminada. Revise Grafana > Explore > Loki con:"
echo '{service="nginx", log_source="access"} |= "503"'
