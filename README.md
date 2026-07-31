# Monitor Linux

Sistema local de monitoreo para Ubuntu 22.04 ARM64. Integra Docker Compose,
Nginx, MySQL, Prometheus, Node Exporter, Filebeat, Grafana Alloy, Loki, Grafana
y N8N. Recopila metricas y registros, correlaciona incidentes y solicita a
Groq un diagnostico estructurado con gravedad, evidencias y acciones.

## Estado de la entrega

- 9 contenedores persistentes, 3 redes Docker y 9 volumenes persistentes.
- Contenedor transitorio de pruebas con ApacheBench (`ab`) y `mysqlslap`.
- 335 000 registros generados localmente en MySQL.
- 9 puntos de monitoreo de host, red, aplicaciones y seguridad.
- Dashboard Grafana, consultas Loki y flujo avanzado de N8N operativos.
- 4 pruebas controladas ejecutadas y analizadas por Groq.
- Cuarta prueba de consultas lentas ejecutada con `mysqlslap`.
- Alertas de Telegram verificadas de extremo a extremo:
  evento -> telemetria -> N8N -> Groq -> JSON validado -> Telegram.

## 1. Requisitos

- Ubuntu Server 22.04 ARM64.
- Docker Engine y Docker Compose v2 o posterior.
- Git, curl y OpenSSL. El instalador agrega ping, netcat y vnStat al host.
- Puertos privados disponibles: 80, 3000, 5678 y 9090.
- Minimo recomendado: 4 CPU, 6 GB de RAM y 60 GB de disco virtual.

## 2. Obtener el proyecto

```bash
git clone https://github.com/jmiguelugalde/Redes.git monitor-linux
cd monitor-linux
```

## 3. Crear las variables privadas

El script genera contrasenas aleatorias para MySQL y Grafana, además de la
clave de cifrado interna de N8N:

```bash
chmod +x scripts/*.sh
./scripts/init-env.sh
```

Para habilitar la etapa de IA, edite `.env` y complete:

```text
GROQ_API_KEY=
TELEGRAM_BOT_TOKEN=        # cuenta personal
TELEGRAM_CHAT_ID=          # cuenta personal
```

No se sube `.env` al repositorio. Git solo va a contener `.env.example`.

Groq es necesario para el diagnostico con IA. Para la entrega completa,
Telegram tambien debe configurarse: el flujo avanzado incluye el nodo
**Enviar a Telegram** habilitado, pero las credenciales reales nunca se
versionan.

## 4. Validar antes de iniciar

```bash
docker compose config --quiet
docker compose run --rm --no-deps filebeat test config --strict.perms=false
./scripts/audit-delivery.sh
```

## 5. Levantar el stack

La primera inicializacion de MySQL genera 335 000 registros y puede tardar
varios minutos:

```bash
docker compose pull
docker compose up -d
docker compose ps
```

Instale el recolector de los cinco puntos de red del host y vuelva a crear
Node Exporter para habilitar su colector textfile:

```bash
sudo ./scripts/install-host-monitoring.sh
docker compose up -d --no-deps --force-recreate node-exporter
docker compose restart prometheus
```

El temporizador mide cada 30 segundos latencia ICMP, DNS, health check HTTP,
puertos TCP y ancho de banda. vnStat conserva el historial de trafico.

Observe el progreso inicial:

```bash
docker compose logs -f mysql
```

Salga de los logs con `Control+C`; los contenedores continuaran ejecutandose.

## 6. Permitir las interfaces en UFW

Los servicios solo se enlazan a la red privada de UTM. Permita el acceso desde
esa misma red:

```bash
sudo ufw allow from 192.168.64.0/24 to any port 80 proto tcp
sudo ufw allow from 192.168.64.0/24 to any port 3000 proto tcp
sudo ufw allow from 192.168.64.0/24 to any port 5678 proto tcp
sudo ufw allow from 192.168.64.0/24 to any port 9090 proto tcp
sudo ufw status verbose
```

## 7. Interfaces

| Servicio | URL desde la Mac | Funcion |
|---|---|---|
| Portal Nginx | http://192.168.64.20 | Estado del sistema y generacion de logs |
| Grafana | http://192.168.64.20:3000 | Dashboard de metricas y logs |
| Prometheus | http://192.168.64.20:9090 | Consultas PromQL y reglas |
| N8N | http://192.168.64.20:5678 | Automatizacion, Groq y Telegram |

MySQL, Loki, Node Exporter, Filebeat y Alloy no publican puertos hacia la red.

La primera vez que abra N8N, cree la cuenta propietaria solicitada por la
interfaz. N8N 2.x ya no utiliza el mecanismo antiguo de autenticacion basica.
Importe `n8n/workflows/monitor-linux-ia-avanzado.json`; las instrucciones estan
en `n8n/workflows/README.md`.

Para importar y publicar el flujo con su disparador automatico de cinco
minutos, ejecute:

```bash
./scripts/activate-n8n-workflow.sh
```

N8N debe mostrar el flujo como **Published** después del reinicio automático
incluido en el script. El nodo de Telegram queda habilitado y solo envía
mensajes cuando los umbrales generan un incidente.

## 8. Verificacion

```bash
./scripts/verify-stack.sh
```

La consulta SQL debe devolver `335000`. En Grafana abra **Explore**, seleccione
Loki y ejecute:

```logql
{job="filebeat"}
```

Genere eventos HTTP 503 controlados con ApacheBench:

```bash
./scripts/simulate-http-errors.sh 100 20
```

Luego consulte:

```logql
{service="nginx", log_source="access"} |= "503"
```

Las tres emulaciones requeridas y una cuarta prueba de consultas lentas cuentan
con procedimientos repetibles en
[`docs/PRUEBAS_OBLIGATORIAS.md`](docs/PRUEBAS_OBLIGATORIAS.md).
Ejecute una prueba a la vez y conserve capturas de la condición, Grafana y el
diagnóstico estructurado de Groq.

Las capturas base verificadas se incluyen en [`evidencias/`](evidencias/) y su
inventario está documentado en [`docs/EVIDENCIAS.md`](docs/EVIDENCIAS.md).

La imagen de pruebas se construye automáticamente la primera vez. Incluye las
herramientas solicitadas por la consigna (`ab` y `mysqlslap`) y solo existe
durante cada prueba; no altera los nueve contenedores persistentes del sistema.

La guia de demostracion de 15 minutos esta en
[`docs/GUIA_DEMO.md`](docs/GUIA_DEMO.md), y el analisis de redes solicitado en
la consigna se encuentra en [`docs/ANALISIS_TEORICO.md`](docs/ANALISIS_TEORICO.md).

## 9. Operacion y diagnostico

```bash
docker compose ps
docker compose logs --tail=100 NOMBRE_DEL_SERVICIO
docker compose restart NOMBRE_DEL_SERVICIO
```

Detener sin borrar datos:

```bash
docker compose stop
```

Detener y retirar contenedores conservando los volumenes:

```bash
docker compose down
```

`docker compose down -v` borra tambien la base de datos y la telemetria; use
esa variante unicamente cuando se desee reinicializar todo desde cero.

## 10. Flujo de registros

Filebeat recopila los registros de Nginx, MySQL y `/var/log/auth.log` del host.
Admite salidas hacia Elasticsearch, Logstash, Kafka, Redis, archivos
y consola, pero no una salida nativa a Loki. Por ello este proyecto utiliza la
ruta verificable:

```text
Nginx/MySQL/auth.log -> Filebeat -> NDJSON compartido -> Grafana Alloy -> Loki
```

Alloy es el agente oficial de Grafana para enviar registros a Loki. Esta
decision evita complementos no oficiales y mantiene los componentes exigidos.

## 11. Estructura de redes y persistencia

| Red | Funcion |
|---|---|
| `frontend` | Publicacion controlada del portal Nginx. |
| `backend` | Red interna y aislada para MySQL. |
| `monitoring` | Prometheus, Loki, Grafana, N8N y recolectores. |

Los nueve volumenes conservan datos de Nginx, MySQL, Prometheus, Loki,
Filebeat, Alloy, Grafana y N8N. Las credenciales reales permanecen en `.env`,
archivo excluido de Git.

## 12. Auditoria y entrega

Antes de entregar o publicar el repositorio ejecute:

```bash
./scripts/audit-delivery.sh
./scripts/verify-stack.sh
```

La primera auditoria valida la estructura, permisos, configuracion de Compose,
ausencia de secretos comunes y contenido minimo. La segunda comprueba el stack
en ejecucion, el portal, Prometheus, Loki y los 335 000 registros de MySQL.

El procedimiento para entregar el usuario de N8N sin publicar la contraseña se
encuentra en [`entrega/PAQUETE_ACCESO_DOCENTE.md`](entrega/PAQUETE_ACCESO_DOCENTE.md).
