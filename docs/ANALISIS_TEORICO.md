# Analisis teorico aplicado

## Hardening, UFW y capas de red

El hardening es la reduccion deliberada de la superficie de ataque. Incluye
retirar servicios innecesarios, aplicar parches, limitar privilegios, proteger
credenciales, filtrar trafico y conservar registros auditables. En Monitor
Linux se materializa con usuario no-root, SSH por llave Ed25519, UFW, Fail2ban,
actualizaciones automaticas, redes Docker separadas y puertos internos sin
publicacion.

UFW es una interfaz de administracion para Netfilter. Sus reglas pueden evaluar
direcciones IP y protocolos de la capa de red, asi como puertos TCP/UDP de la
capa de transporte. Por ello no pertenece exclusivamente a una sola capa del
modelo OSI: aplica controles principalmente en las capas 3 y 4.

## Docker Compose y el modelo pull de Prometheus

Docker Compose describe servicios, redes, volumenes, variables, dependencias,
health checks y politicas de reinicio en un archivo declarativo. Frente a una
instalacion manual, facilita reproducibilidad, aislamiento, versionamiento y
recuperacion. El profesor puede obtener el mismo ecosistema sin reconstruir a
mano nueve instalaciones diferentes.

Prometheus utiliza principalmente un modelo pull: abre conexiones HTTP hacia
los endpoints configurados y obtiene muestras en formato de exposicion. HTTP
pertenece a la capa de aplicacion y utiliza TCP como transporte. El intervalo
de scraping del proyecto es de 15 segundos.

## API REST, Groq y webhook

Una API REST expone recursos u operaciones mediante HTTP y representaciones
como JSON. N8N consume la API de Groq con una solicitud HTTPS, un encabezado de
autorizacion Bearer y un cuerpo JSON. HTTPS pertenece a la capa de aplicacion,
se protege con TLS y normalmente utiliza TCP.

Un webhook invierte el patron de consulta periodica: el proveedor envia una
solicitud HTTP a una URL cuando ocurre un evento. Telegram puede entregar
actualizaciones a un webhook publico; para enviar un mensaje desde este
proyecto, N8N utiliza directamente el metodo HTTP de la Bot API. Esta etapa
quedó habilitada y verificada con una alerta real posterior al diagnóstico de
Groq.

## Prueba de carga, prueba de estres y consultas sin indice

Una prueba de carga comprueba el comportamiento ante un volumen esperado o
creciente. Una prueba de estres lleva el sistema mas alla de su capacidad para
identificar el punto de degradacion y observar su recuperacion. Los escenarios
de 100 respuestas 503, 70 conexiones concurrentes y detencion temporal de
Nginx son controlados, reversibles y se ejecutan de uno en uno.

Cuando una consulta filtra o relaciona columnas sin un indice util, MySQL puede
realizar un recorrido de muchas filas, aumentar operaciones de entrada/salida
y sostener bloqueos o conexiones por mas tiempo. La saturacion de conexiones
TCP consume sockets, memoria y estructuras del servidor; al alcanzar
`max_connections`, MySQL rechaza nuevas sesiones con ERROR 1040.

## Viaje de un paquete desde el navegador hasta el servidor

1. El usuario escribe la direccion del portal. Si utiliza un nombre, el equipo
   consulta DNS y obtiene una direccion IP.
2. La aplicacion solicita al sistema operativo una conexion TCP al puerto 80.
3. TCP realiza el saludo SYN, SYN-ACK y ACK, asigna numeros de secuencia y
   divide la informacion en segmentos.
4. IP agrega las direcciones de origen y destino. El equipo consulta su tabla
   de rutas y decide entregar el paquete al gateway de la red compartida UTM.
5. La capa de enlace encapsula el paquete en una trama. ARP permite conocer la
   direccion MAC del siguiente salto dentro de la red local.
6. Los dispositivos conmutan tramas localmente y enrutan paquetes entre redes.
   Cada router evalua la direccion IP destino; el contenido puede recorrer
   rutas diferentes porque Internet usa conmutacion por paquetes.
7. UFW evalua origen, protocolo y puerto. Si la regla permite el trafico,
   Docker aplica su traduccion y entrega la conexion al contenedor Nginx.
8. Nginx procesa HTTP y devuelve una respuesta. TCP confirma los bytes y
   retransmite segmentos perdidos; el navegador reconstruye y presenta la
   pagina.

## Acceso seguro desde redes moviles y direccionamiento dinamico

Un ingeniero movil no deberia conectarse directamente a puertos administrativos
publicados mediante port forwarding. La opcion recomendada es un canal Zero
Trust o una VPN con autenticacion fuerte, TLS, control de identidad y registro
de auditoria. El servidor inicia una conexion saliente hacia el proveedor o la
red privada virtual, por lo que no necesita aceptar conexiones entrantes desde
Internet.

Las redes moviles utilizan direcciones dinamicas y con frecuencia CGNAT. La IP
del telefono puede cambiar durante la sesion y no es apropiada como identidad
permanente. La arquitectura debe autenticar usuarios y dispositivos, tolerar
reconexiones, emplear nombres DNS y mantener sesiones cifradas. Un tunel
saliente tambien evita depender de una IP publica fija en el servidor.

## QoS para voz y video de soporte

La voz y el video en tiempo real necesitan mas que ancho de banda promedio:
requieren latencia baja, variacion de retardo controlada, pocas perdidas y
prioridad durante congestion. Como objetivos de diseno se propone latencia de
ida menor a 150 ms para voz interactiva, jitter menor a 30 ms y perdida menor
al 1 %, ajustados posteriormente mediante mediciones reales.

La red puede clasificar trafico con DSCP, aplicar colas de baja latencia para
voz, reservar capacidad, controlar trafico no critico y monitorear perdida,
jitter y uso de enlaces. RTP transporta medios en tiempo real; un buffer de
jitter compensa variaciones a costa de agregar retardo. La capacidad debe
dimensionarse para los flujos concurrentes y conservar margen para picos.

## Referencias base

- Canonical. Ubuntu Server security documentation.
- Docker, Inc. Docker Compose documentation.
- Grafana Labs. Grafana Loki documentation.
- IETF. RFC 2475, An Architecture for Differentiated Services.
- IETF. RFC 3550, RTP: A Transport Protocol for Real-Time Applications.
- n8n GmbH. n8n documentation.
- Prometheus Authors. Prometheus overview.
