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
  benchmark/Dockerfile
  scripts/activate-n8n-workflow.sh scripts/generar-paquete-acceso.sh
  docs/ARCHITECTURE.md docs/PRUEBAS_OBLIGATORIAS.md docs/EVIDENCIAS.md
  evidencias/01-ufw.png evidencias/02-contenedores.png
  evidencias/03-dashboard.png evidencias/04-loki-ssh.png
  evidencias/05-n8n-workflow.png evidencias/06-telegram-alerta.png
  entrega/PAQUETE_ACCESO_DOCENTE.md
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
[[ "$service_count" -eq 10 ]] && pass "9 servicios persistentes y 1 benchmark transitorio" || fail "Se esperaban 10 servicios declarados y se encontraron $service_count"

if python3 -c 'import json; assert json.load(open("n8n/workflows/monitor-linux-ia-avanzado.json"))["active"] is True'; then
  pass "Flujo avanzado marcado como activo"
else
  fail "El flujo avanzado no esta marcado como activo"
fi

if python3 -c 'import json; d=json.load(open("n8n/workflows/monitor-linux-ia-avanzado.json")); assert any(n.get("name") == "Enviar a Telegram" and n.get("disabled") is not True for n in d["nodes"])'; then
  pass "Telegram esta habilitado"
else
  fail "El nodo Telegram debe permanecer habilitado"
fi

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
