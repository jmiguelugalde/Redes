#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

duration="${1:-150}"
if ! [[ "$duration" =~ ^[0-9]+$ ]] || (( duration < 90 )); then
  echo "La duracion debe ser un entero de al menos 90 segundos." >&2
  exit 1
fi

restore_nginx() {
  echo
  echo "Restaurando Nginx..."
  docker compose start nginx >/dev/null
  sudo systemctl start monitor-network-metrics.service
  echo "Nginx restaurado y metricas actualizadas."
}

trap restore_nginx EXIT INT TERM

echo "Deteniendo Nginx durante ${duration} segundos..."
docker compose stop nginx
sudo systemctl start monitor-network-metrics.service

echo
echo "La falla esta activa. En otra terminal:"
echo "  1. Compruebe: curl -I --max-time 3 http://192.168.64.20"
echo "  2. Abra N8N y ejecute manualmente el flujo avanzado."
echo "  3. Capture el diagnostico de Groq antes de que termine el contador."
echo

remaining="$duration"
while (( remaining > 0 )); do
  echo "Falla activa: quedan ${remaining} segundos."
  sleep 30
  remaining=$((remaining - 30))
  sudo systemctl start monitor-network-metrics.service
done

trap - EXIT INT TERM
restore_nginx
