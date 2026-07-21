# Arquitectura de Monitor Linux

```mermaid
flowchart LR
    Mac[MacBook Air M5] -->|SSH y navegador| VM[Ubuntu 22.04 ARM64]
    VM --> Docker[Docker Engine]
    Docker --> Nginx[Nginx]
    Docker --> MySQL[MySQL]
    VM --> Node[Node Exporter]
    Node -->|metricas| Prom[Prometheus]
    Nginx -->|access/error logs| FB[Filebeat]
    MySQL -->|slow/error logs| FB
    FB -->|eventos NDJSON normalizados| Alloy[Grafana Alloy]
    Alloy -->|Loki push API| Loki[Loki]
    Prom --> Grafana[Grafana]
    Loki --> Grafana
    Prom --> N8N[N8N]
    Loki --> N8N
    N8N --> Groq[Groq API]
    N8N --> Telegram[Telegram Bot API]
```

## Decisiones tecnicas

- La maquina virtual ARM64 permite demostrar hardening real con UFW, fail2ban,
  SSH y actualizaciones automaticas, en lugar de simularlo sobre macOS.
- MySQL y Loki no publican puertos en el host. Solo son accesibles desde redes
  internas de Docker.
- Los puertos de las interfaces se enlazan exclusivamente a `192.168.64.20`, la
  red privada de UTM.
- Filebeat no posee salida nativa compatible con Loki. Filebeat recopila y
  normaliza los eventos; Alloy lee su salida NDJSON y utiliza la API nativa de
  Loki. De esta forma se preserva Filebeat como agente exigido sin afirmar una
  integracion directa que no existe.
- Las imagenes estan fijadas a versiones concretas y disponibles para ARM64.
- La base de datos se genera localmente con 335 000 formulas; no es necesario
  almacenar un archivo SQL masivo en Git.
