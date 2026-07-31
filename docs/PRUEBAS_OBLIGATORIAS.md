# Pruebas obligatorias de Monitor Linux

Estas pruebas son controladas y deben ejecutarse una por una. Antes de comenzar,
confirme que `docker compose ps` muestra el stack operativo y que el flujo
**Monitor Linux - Correlacion IA Avanzada** se puede ejecutar manualmente.

## Evidencia que debe conservarse

Para cada escenario capture:

1. El comando que genera la condición.
2. Los registros o métricas observados en Grafana.
3. La salida JSON de Groq con gravedad, resumen, causa, evidencias y tres acciones.
4. El mensaje de Telegram generado por el flujo publicado.

## Escenario 1: errores HTTP 503 en Nginx

```bash
./scripts/simulate-http-errors.sh 100 20
```

Consulta de Loki:

```logql
{service="nginx", log_source="access"} |= "503"
```

El script construye un contenedor transitorio e invoca formalmente
`ab -n 100 -c 20`. El resultado esperado es 100 solicitudes completas, 100
respuestas no 2xx, al menos 50 errores en cinco minutos y diagnóstico de IA.

## Escenario 2: saturación de conexiones MySQL

```bash
./scripts/simulate-mysql-connections.sh 70 12 40
```

Espere entre 30 y 60 segundos. En Grafana Explore consulte:

```logql
{service="mysql", log_source=~"error|slow-query"}
```

Ejecute manualmente el flujo avanzado de N8N. El resultado esperado es un
incidente MySQL con conexiones rechazadas y consultas retenidas. El script baja
temporalmente el límite de 200 a 40, genera 70 conexiones concurrentes y restaura
automáticamente el valor original. Así se reproduce la condición con menor uso
de memoria en la máquina virtual. La carga se genera con `mysqlslap`, ejecutado
desde el mismo contenedor transitorio de herramientas de prueba.

## Escenario 3: caída controlada del portal Nginx

Abra dos terminales SSH. En la primera ejecute:

```bash
./scripts/simulate-nginx-outage.sh 150
```

El script detiene Nginx, actualiza las métricas del host y lo restaura
automáticamente. Mientras la falla esté activa, use la segunda terminal para
confirmar que el portal no responde:

```bash
curl -I --max-time 3 http://192.168.64.20
```

Luego ejecute manualmente el flujo avanzado en N8N. El resultado esperado es
`monitor_http_success = 0`, puerto TCP 80 no disponible y un diagnóstico de IA
que identifique la caída del servicio. Al terminar, compruebe la recuperación:

```bash
curl -fsS http://192.168.64.20/health
docker compose ps nginx
```

## Cierre de cada prueba

No ejecute dos escenarios simultáneamente. Antes de iniciar el siguiente,
espere cinco minutos o confirme en Loki que la ventana anterior ya no afecta el
conteo. Esto evita que la IA mezcle causas diferentes en un mismo incidente.

## Prueba adicional completada: consultas lentas

La cuarta prueba se ejecutó para superar el nivel mínimo de la rúbrica. Genera
consultas mayores al umbral de dos segundos configurado en MySQL:

```bash
./scripts/simulate-mysql-slow.sh 24 12
```

Consulte `{service="mysql", log_source="slow-query"}` en Loki y repita la
ejecución manual del flujo avanzado. El resultado verificado fue:

- 24 consultas con concurrencia 12.
- Promedio de 6,010 segundos para el lote.
- 24 eventos `slow-query` en la ventana de cinco minutos.
- Diagnóstico Groq de gravedad media con tres acciones recomendadas.

## Resultado de mensajeria

Con las variables `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` cargadas en `.env`,
el nodo habilitado **Enviar a Telegram** entregó la alerta analizada por Groq.
La captura se conserva en `evidencias/06-telegram-alerta.png`.
