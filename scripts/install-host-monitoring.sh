#!/usr/bin/env bash
set -euo pipefail

if [[ "$EUID" -ne 0 ]]; then
  echo "Ejecute este instalador con sudo." >&2
  exit 1
fi

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
project_dir="$(cd "$script_dir/.." && pwd)"

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y iputils-ping curl netcat-openbsd vnstat

install -d -m 0755 /var/lib/node_exporter/textfile_collector /var/lib/monitor-linux
install -m 0755 "$project_dir/scripts/collect-network-metrics.sh" /usr/local/sbin/monitor-network-metrics
install -m 0644 "$project_dir/systemd/monitor-network-metrics.service" /etc/systemd/system/monitor-network-metrics.service
install -m 0644 "$project_dir/systemd/monitor-network-metrics.timer" /etc/systemd/system/monitor-network-metrics.timer

systemctl daemon-reload
systemctl enable --now vnstat
systemctl enable --now monitor-network-metrics.timer
systemctl start monitor-network-metrics.service

echo "Monitoreo de red instalado y temporizador activo."
