# Inventario de evidencias

| Archivo | Evidencia |
|---|---|
| `evidencias/01-ufw.png` | UFW activo y puertos limitados a la red privada. |
| `evidencias/02-contenedores.png` | Stack Docker en ejecucion. |
| `evidencias/03-dashboard.png` | Dashboard con los nueve puntos de monitoreo. |
| `evidencias/04-loki-ssh.png` | Consulta Loki de eventos de autenticacion. |
| `evidencias/05-n8n-workflow.png` | Flujo de N8N importado. |
| `evidencias/06-telegram-alerta.png` | Alerta real recibida después del análisis de Groq. |

## Resultados de los escenarios

| Escenario | Resultado observado | Diagnostico Groq |
|---|---|---|
| ApacheBench: 100 solicitudes HTTP 503, concurrencia 20 | Supero el umbral de 50 en 5 minutos. | Alta; incidente aislado en la capa web. |
| mysqlslap: 70 conexiones, limite temporal 40 | 30 rechazos y 40 eventos. | Media; revisar consultas, umbral y recursos. |
| Caida temporal de Nginx | HTTP y puerto 80 cambiaron a cero. | Alta; verificar servicio, configuracion y logs. |
| mysqlslap: 24 consultas lentas, concurrencia 12 | 24 eventos `slow-query` con tiempos superiores a 3 s. | Media; optimizar consultas y mantener monitoreo. |

## Verificacion de mensajeria

La evidencia `06-telegram-alerta.png` confirma el recorrido completo
Nginx -> Filebeat/Alloy -> Loki -> N8N -> Groq -> Telegram. El mensaje incluye
gravedad, resumen, causa probable, evidencias y tres acciones recomendadas.

Las respuestas completas se incorporan al informe de ingenieria. Ninguna
captura contiene credenciales, tokens o claves privadas.
