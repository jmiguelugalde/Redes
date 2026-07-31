#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

workflow_file="n8n/workflows/monitor-linux-ia-avanzado.json"
container_file="/workflows/monitor-linux-ia-avanzado.json"

if [[ ! -f "$workflow_file" ]]; then
  echo "No se encontro ${workflow_file}." >&2
  exit 1
fi

workflow_id="$(python3 -c 'import json; print(json.load(open("n8n/workflows/monitor-linux-ia-avanzado.json", encoding="utf-8"))["id"])')"

if [[ -z "$workflow_id" ]]; then
  echo "El flujo no contiene un identificador valido." >&2
  exit 1
fi

if ! docker compose ps --status running --services | grep -qx n8n; then
  echo "N8N no esta ejecutandose. Iniciandolo..."
  docker compose up -d n8n
fi

echo "Importando la version controlada del flujo ${workflow_id}..."
docker compose exec -T n8n n8n import:workflow --input="$container_file"

echo "Publicando el flujo para activar el disparador automatico de cinco minutos..."
docker compose exec -T n8n n8n publish:workflow --id="$workflow_id"

echo "Reiniciando N8N para aplicar el estado publicado..."
docker compose restart n8n

echo
echo "Flujo publicado: Monitor Linux - Correlacion IA Avanzada"
echo "ID: ${workflow_id}"
echo "Frecuencia: cada 5 minutos"
echo "Telegram: habilitado; requiere TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID validos"
echo "Compruebe en N8N que el flujo muestre el estado Published."
