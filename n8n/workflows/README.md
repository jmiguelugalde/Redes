# Flujo de N8N

`monitor-linux-ia.json` es un flujo importable y se entrega desactivado. Las
credenciales de Groq y Telegram se leen desde `.env`; no se guardan dentro del
archivo JSON ni deben almacenarse en Git.

`monitor-linux-ia-avanzado.json` agrega correlacion multi-fuente: metricas de
Prometheus, errores Nginx, eventos MySQL y fallos SSH consultados desde Loki.
Groq trabaja en modo JSON, y un nodo de codigo valida el esquema antes de que
el mensaje llegue a Telegram. Este es el flujo recomendado para la entrega
final. El flujo se entrega activo y el nodo de Telegram permanece habilitado.

El flujo tiene esta ruta:

1. Disparador cada 5 minutos.
2. Consulta HTTP a `http://prometheus:9090/api/v1/query`.
3. Evaluacion de los umbrales CPU 85 %, RAM 90 % y disco 85 %.
4. Solicitud a la API de Groq para redactar un diagnostico breve.
5. Envio de la alerta mediante la API de Telegram.

## Importacion

1. Complete `GROQ_API_KEY`, `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID` en `.env`.
2. Reinicie N8N con `docker compose up -d --force-recreate n8n`.
3. Ejecute `./scripts/activate-n8n-workflow.sh` desde la raiz del proyecto.
4. El script importa el archivo, publica el flujo y reinicia N8N.
5. Abra N8N y confirme que el flujo muestre **Published**.
6. Confirme que **Cada 5 minutos** este conectado y que **Enviar a Telegram**
   permanezca habilitado.

N8N 2.x reemplazo el interruptor activo/inactivo por el modelo de
publicacion. Por esa razon no basta con importar un JSON con `active=true`: el
script ejecuta `publish:workflow` y reinicia el servicio para aplicar el estado
guardado en la base de datos.

El flujo solo llega a Groq cuando al menos un umbral es superado. Para una
demostracion controlada ejecute `scripts/simulate-http-errors.sh 100 20`, espere
30 segundos y ejecute manualmente el flujo. Revise los nodos **Evaluar y
correlacionar**, **Diagnosticar con Groq JSON**, **Validar JSON IA** y
**Enviar a Telegram**.

N8N 2.x utiliza administracion de usuarios integrada. Al abrir la interfaz por
primera vez, el profesor debe crear la cuenta propietaria; las antiguas variables
`N8N_BASIC_AUTH_USER` y `N8N_BASIC_AUTH_PASSWORD` no se usan en este despliegue.
El usuario ya creado se entrega mediante el paquete cifrado descrito en
`entrega/PAQUETE_ACCESO_DOCENTE.md`; la contraseña nunca se versiona.
