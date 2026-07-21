#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

if [[ -f .env ]]; then
  echo "El archivo .env ya existe; no se modifico."
  exit 0
fi

cp .env.example .env

mysql_root_password="$(openssl rand -hex 24)"
mysql_app_password="$(openssl rand -hex 24)"
grafana_password="$(openssl rand -hex 18)"
n8n_encryption_key="$(openssl rand -hex 32)"

sed -i "s/^MYSQL_ROOT_PASSWORD=.*/MYSQL_ROOT_PASSWORD=${mysql_root_password}/" .env
sed -i "s/^MYSQL_PASSWORD=.*/MYSQL_PASSWORD=${mysql_app_password}/" .env
sed -i "s/^GRAFANA_ADMIN_PASSWORD=.*/GRAFANA_ADMIN_PASSWORD=${grafana_password}/" .env
sed -i "s/^N8N_ENCRYPTION_KEY=.*/N8N_ENCRYPTION_KEY=${n8n_encryption_key}/" .env
chmod 600 .env

echo "Se creo .env con contrasenas aleatorias."
echo "Edite GROQ_API_KEY, TELEGRAM_BOT_TOKEN y TELEGRAM_CHAT_ID cuando esten disponibles."
