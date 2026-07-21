#!/usr/bin/env bash
set -euo pipefail

project_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$project_dir"

output_file="entrega/credenciales-docente.txt.enc"
temporary_file="$(mktemp)"
trap 'rm -f "$temporary_file"' EXIT INT TERM
umask 077

read -r -p "Correo/usuario propietario de N8N: " n8n_user
read -r -s -p "Contrasena actual de N8N: " n8n_password
printf '\n'
read -r -s -p "Repita la contrasena de N8N: " n8n_password_confirm
printf '\n'

if [[ -z "$n8n_user" || -z "$n8n_password" ]]; then
  echo "El usuario y la contrasena no pueden quedar vacios." >&2
  exit 1
fi

if [[ "$n8n_password" != "$n8n_password_confirm" ]]; then
  echo "Las contrasenas no coinciden." >&2
  exit 1
fi

cat >"$temporary_file" <<EOF
PAQUETE DE ACCESO DOCENTE - MONITOR LINUX

Repositorio: https://github.com/jmiguelugalde/Redes
N8N: http://192.168.64.20:5678
Usuario N8N: ${n8n_user}
Contrasena N8N: ${n8n_password}

Nota: el servidor solo es accesible desde la red privada de UTM.
No se incluyen claves de Groq, Telegram, SSH, MySQL ni Grafana.
EOF

echo "Ahora defina una contrasena distinta para cifrar el archivo de entrega."
openssl enc -aes-256-cbc -salt -pbkdf2 -in "$temporary_file" -out "$output_file"
chmod 600 "$output_file"

unset n8n_password n8n_password_confirm
echo
echo "Paquete cifrado creado en: ${output_file}"
echo "El archivo esta excluido de Git. Entreguelo por un canal privado y comunique"
echo "la contrasena de descifrado por un segundo canal, nunca en el repositorio."
echo "Para descifrarlo:"
echo "openssl enc -d -aes-256-cbc -pbkdf2 -in ${output_file} -out credenciales-docente.txt"
