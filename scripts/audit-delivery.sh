#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

failures=0

pass() { printf 'OK   %s\n' "$1"; }
fail() { printf 'FAIL %s\n' "$1" >&2; failures=$((failures + 1)); }

required=(
  docker-compose.yml .env.example README.md
  nginx/nginx.conf mysql/init/01-schema.sql
  prometheus/prometheus.yml prometheus/alerts.yml
  filebeat/filebeat.yml loki/loki-config.yml alloy/config.alloy
  grafana/provisioning/datasources/datasources.yml
  grafana/dashboards/monitor-linux-overview.json
  n8n/workflows/monitor-linux-ia-avanzado.json
  docs/ARCHITECTURE.md docs/PRUEBAS_OBLIGATORIAS.md
)

for path in "${required[@]}"; do
  [[ -f "$path" ]] && pass "$path" || fail "Falta $path"
done

if [[ -f .env ]]; then
  fail ".env existe en el arbol de entrega; no debe publicarse"
else
  pass ".env no esta incluido"
fi

if command -v docker >/dev/null 2>&1; then
  if docker compose --env-file .env.example config --quiet; then
    pass "docker compose config"
  else
    fail "docker compose config"
  fi
else
  printf 'WARN Docker no disponible; se omite validacion de Compose.\n'
fi

service_count="$(awk '/^  [a-z0-9-]+:$/ {if (in_services) count++} /^services:$/ {in_services=1} /^networks:$/ {in_services=0} END {print count+0}' docker-compose.yml)"
[[ "$service_count" -eq 9 ]] && pass "9 servicios declarados" || fail "Se esperaban 9 servicios y se encontraron $service_count"

if rg -n --hidden -S 'gsk_[A-Za-z0-9_-]{20,}|bot[0-9]{6,}:[A-Za-z0-9_-]{20,}' . \
  --glob '!.git/**' --glob '!.env' --glob '!*.docx' --glob '!*.pptx' >/tmp/monitor-linux-secrets.txt; then
  cat /tmp/monitor-linux-secrets.txt >&2
  fail "Se detectaron patrones que parecen secretos"
else
  pass "No se detectaron claves Groq o Telegram"
fi

if (( failures > 0 )); then
  printf '\nAuditoria terminada con %d error(es).\n' "$failures" >&2
  exit 1
fi

printf '\nAuditoria de entrega completada sin errores.\n'
