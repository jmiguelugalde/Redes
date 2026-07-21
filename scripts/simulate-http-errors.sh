#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

requests="${1:-100}"
concurrency="${2:-20}"

if ! [[ "$requests" =~ ^[0-9]+$ ]] || (( requests < 50 || requests > 1000 )); then
  echo "Use entre 50 y 1000 solicitudes." >&2
  exit 1
fi

if ! [[ "$concurrency" =~ ^[0-9]+$ ]] || (( concurrency < 1 || concurrency > requests )); then
  echo "La concurrencia debe estar entre 1 y la cantidad de solicitudes." >&2
  exit 1
fi

mkdir -p evidencias-runtime
result_file="evidencias-runtime/ab-$(date +%Y%m%d-%H%M%S).txt"

echo "Preparando ApacheBench (ab) para ARM64..."
docker compose --profile tests build benchmark >/dev/null

echo "Generando ${requests} solicitudes con concurrencia ${concurrency}..."
set +e
output="$(docker compose --profile tests run --rm --no-deps benchmark \
  "ab -r -n ${requests} -c ${concurrency} http://nginx/simulate-error" 2>&1)"
result=$?
set -e

printf '%s\n' "$output" | tee "$result_file"

completed="$(printf '%s\n' "$output" | awk -F: '/Complete requests/ {gsub(/[[:space:]]/, "", $2); print $2; exit}')"
non_2xx="$(printf '%s\n' "$output" | awk -F: '/Non-2xx responses/ {gsub(/[[:space:]]/, "", $2); print $2; exit}')"

if [[ "$completed" != "$requests" ]]; then
  echo "ApacheBench no completo las ${requests} solicitudes (codigo ${result})." >&2
  exit 1
fi

echo
echo "Prueba formal completada con ApacheBench: ${completed} solicitudes; respuestas no 2xx: ${non_2xx:-0}."
echo "Resultado guardado localmente en ${result_file} (excluido de Git)."
echo "Espere entre 30 y 60 segundos y revise Grafana > Explore > Loki con:"
echo '{service="nginx", log_source="access"} |= "503"'
