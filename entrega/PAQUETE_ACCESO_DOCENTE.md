# Paquete de acceso para revisión docente

## Accesos públicos de la entrega

- Repositorio: <https://github.com/jmiguelugalde/Redes>
- N8N en la red privada UTM: <http://192.168.64.20:5678>
- Grafana en la red privada UTM: <http://192.168.64.20:3000>
- Prometheus en la red privada UTM: <http://192.168.64.20:9090>
- Portal Nginx en la red privada UTM: <http://192.168.64.20>

## Credencial de N8N

El usuario propietario y su contraseña **no se almacenan en GitHub**. El
responsable del proyecto genera un archivo cifrado local mediante:

```bash
./scripts/generar-paquete-acceso.sh
```

El resultado `entrega/credenciales-docente.txt.enc` está excluido de Git. Debe
enviarse al docente por un canal privado. La contraseña para descifrarlo debe
comunicarse por un canal distinto, por ejemplo archivo por AirDrop y clave por
mensaje privado.

Para descifrar el paquete:

```bash
openssl enc -d -aes-256-cbc -pbkdf2 \
  -in credenciales-docente.txt.enc \
  -out credenciales-docente.txt
```

El paquete solo contiene el usuario y la contraseña de N8N. No incluye la
clave privada SSH, `N8N_ENCRYPTION_KEY`, contraseñas de bases de datos ni claves
de las API de Groq o Telegram.

## Condición de acceso

Las interfaces están limitadas por UFW a `192.168.64.0/24`. Por ello, la
revisión debe realizarse desde la Mac anfitriona o desde una sesión compartida
con acceso a la red privada de UTM. El repositorio permite reconstruir la
solución en otro equipo sin publicar secretos.
