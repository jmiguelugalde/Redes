# Guia de demostracion de 15 minutos

## Preparacion

1. Iniciar la maquina `Linux-Monitor` en UTM.
2. Conectarse: `ssh -l monitoradmin 192.168.64.20`.
3. Ejecutar:

```bash
cd /home/monitoradmin/monitor-linux-final
docker compose up -d
./scripts/verify-stack.sh
```

4. Abrir Grafana, Prometheus y N8N en pestanas separadas.

## Recorrido sugerido

### Infraestructura

```bash
dpkg --print-architecture
docker compose ps
sudo ufw status verbose
sudo fail2ban-client status
```

Explicar: Ubuntu ARM64, nueve contenedores, tres redes Docker, nueve volumenes,
usuario no-root, UFW, Fail2ban y SSH por llave.

### Metricas

En Prometheus consultar `up`, `monitor_ping_success`,
`monitor_ping_latency_ms` y `monitor_http_success`. En Grafana mostrar CPU,
RAM, red, DNS, HTTP, puertos, ancho de banda y registros.

### Evento, N8N y Groq

```bash
./scripts/simulate-http-errors.sh 100
```

Esperar 30 segundos. En Grafana Explore ejecutar:

```logql
{service="nginx", log_source="access"} |= "503"
```

En N8N abrir **Monitor Linux - Correlacion IA Avanzada**, ejecutar el flujo y
mostrar, en orden:

1. `Logs Nginx 5m`.
2. `Evaluar y correlacionar`.
3. `Diagnosticar con Groq JSON`.
4. `Validar JSON IA`.
5. `Enviar a Telegram`.

El resultado esperado contiene gravedad alta, resumen, causa probable,
evidencias y tres acciones recomendadas. Al finalizar, muestre el mismo
diagnóstico recibido en el bot de Telegram.

### Cierre

Mostrar `docs/PRUEBAS_OBLIGATORIAS.md`, el informe final y la estructura del
repositorio. Explicar que se completaron tres escenarios obligatorios, una
prueba adicional de consultas lentas y que todas las pruebas son reversibles.

## Recuperacion rapida

```bash
docker compose up -d
curl -fsS http://192.168.64.20/health
docker compose ps
```
