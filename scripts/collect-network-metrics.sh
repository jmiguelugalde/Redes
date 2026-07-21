#!/usr/bin/env bash
set -uo pipefail

output_dir="${MONITOR_TEXTFILE_DIR:-/var/lib/node_exporter/textfile_collector}"
state_dir="${MONITOR_STATE_DIR:-/var/lib/monitor-linux}"
ping_target="${MONITOR_PING_TARGET:-1.1.1.1}"
dns_name="${MONITOR_DNS_NAME:-ubuntu.com}"
http_url="${MONITOR_HTTP_URL:-http://192.168.64.20/health}"
tcp_host="${MONITOR_TCP_HOST:-192.168.64.20}"
interface="${MONITOR_INTERFACE:-$(ip route show default 2>/dev/null | awk 'NR==1 {print $5}')}"

install -d -m 0755 "$output_dir" "$state_dir"
tmp_file="$(mktemp "$output_dir/network.prom.XXXXXX")"
trap 'rm -f "$tmp_file"' EXIT

ping_success=0
ping_latency_ms=0
if ping_output="$(ping -c 3 -W 2 "$ping_target" 2>/dev/null)"; then
  ping_success=1
  ping_latency_ms="$(awk -F/ '/^rtt/ {print $5}' <<<"$ping_output")"
  ping_latency_ms="${ping_latency_ms:-0}"
fi

dns_success=0
if getent ahostsv4 "$dns_name" >/dev/null 2>&1; then
  dns_success=1
fi

http_success=0
http_status=0
http_duration=0
if http_result="$(curl -sS -o /dev/null --max-time 5 -w '%{http_code} %{time_total}' "$http_url" 2>/dev/null)"; then
  read -r http_status http_duration <<<"$http_result"
  if [[ "$http_status" == "200" ]]; then
    http_success=1
  fi
fi

tcp_metric() {
  local port="$1"
  local status=0
  if nc -z -w 2 "$tcp_host" "$port" >/dev/null 2>&1; then
    status=1
  fi
  printf 'monitor_tcp_port_up{host="%s",port="%s"} %s\n' "$tcp_host" "$port" "$status"
}

mysql_status=0
if docker inspect --format '{{.State.Health.Status}}' monitor-mysql 2>/dev/null | grep -qx healthy; then
  mysql_status=1
fi

rx_mbps=0
tx_mbps=0
if [[ -n "$interface" && -r "/sys/class/net/$interface/statistics/rx_bytes" ]]; then
  now="$(date +%s)"
  rx_now="$(<"/sys/class/net/$interface/statistics/rx_bytes")"
  tx_now="$(<"/sys/class/net/$interface/statistics/tx_bytes")"
  state_file="$state_dir/network.state"
  if [[ -r "$state_file" ]]; then
    read -r previous_time previous_rx previous_tx <"$state_file" || true
    elapsed=$((now - ${previous_time:-now}))
    if (( elapsed > 0 )); then
      rx_mbps="$(awk -v current="$rx_now" -v previous="${previous_rx:-$rx_now}" -v seconds="$elapsed" 'BEGIN {printf "%.6f", ((current-previous)*8)/(seconds*1000000)}')"
      tx_mbps="$(awk -v current="$tx_now" -v previous="${previous_tx:-$tx_now}" -v seconds="$elapsed" 'BEGIN {printf "%.6f", ((current-previous)*8)/(seconds*1000000)}')"
    fi
  fi
  printf '%s %s %s\n' "$now" "$rx_now" "$tx_now" >"$state_file"
fi

vnstat_active=0
if command -v vnstat >/dev/null 2>&1 && systemctl is-active --quiet vnstat; then
  vnstat_active=1
fi

{
  echo '# HELP monitor_ping_success Conectividad ICMP con el destino configurado.'
  echo '# TYPE monitor_ping_success gauge'
  printf 'monitor_ping_success{target="%s"} %s\n' "$ping_target" "$ping_success"
  echo '# HELP monitor_ping_latency_ms Latencia ICMP promedio en milisegundos.'
  echo '# TYPE monitor_ping_latency_ms gauge'
  printf 'monitor_ping_latency_ms{target="%s"} %s\n' "$ping_target" "$ping_latency_ms"
  echo '# HELP monitor_dns_success Resolucion correcta del nombre configurado.'
  echo '# TYPE monitor_dns_success gauge'
  printf 'monitor_dns_success{name="%s"} %s\n' "$dns_name" "$dns_success"
  echo '# HELP monitor_http_success Health check HTTP con codigo 200.'
  echo '# TYPE monitor_http_success gauge'
  printf 'monitor_http_success{url="%s"} %s\n' "$http_url" "$http_success"
  echo '# HELP monitor_http_status_code Ultimo codigo HTTP recibido.'
  echo '# TYPE monitor_http_status_code gauge'
  printf 'monitor_http_status_code{url="%s"} %s\n' "$http_url" "$http_status"
  echo '# HELP monitor_http_duration_seconds Duracion del health check HTTP.'
  echo '# TYPE monitor_http_duration_seconds gauge'
  printf 'monitor_http_duration_seconds{url="%s"} %s\n' "$http_url" "$http_duration"
  echo '# HELP monitor_tcp_port_up Disponibilidad de un puerto TCP critico.'
  echo '# TYPE monitor_tcp_port_up gauge'
  tcp_metric 80
  tcp_metric 3000
  tcp_metric 5678
  tcp_metric 9090
  printf 'monitor_tcp_port_up{host="mysql-internal",port="3306"} %s\n' "$mysql_status"
  echo '# HELP monitor_bandwidth_receive_mbps Trafico recibido por segundo en Mbps.'
  echo '# TYPE monitor_bandwidth_receive_mbps gauge'
  printf 'monitor_bandwidth_receive_mbps{device="%s"} %s\n' "$interface" "$rx_mbps"
  echo '# HELP monitor_bandwidth_transmit_mbps Trafico enviado por segundo en Mbps.'
  echo '# TYPE monitor_bandwidth_transmit_mbps gauge'
  printf 'monitor_bandwidth_transmit_mbps{device="%s"} %s\n' "$interface" "$tx_mbps"
  echo '# HELP monitor_vnstat_active Estado del servicio de historial de trafico vnStat.'
  echo '# TYPE monitor_vnstat_active gauge'
  printf 'monitor_vnstat_active{device="%s"} %s\n' "$interface" "$vnstat_active"
} >"$tmp_file"

chmod 0644 "$tmp_file"
mv -f "$tmp_file" "$output_dir/network.prom"
trap - EXIT
