# Entrega final de Monitor Linux

## Artefactos principales

- `Informe_Final_Monitor_Linux.docx`: informe de ingeniería de 23 páginas.
- `Presentacion_Final_Monitor_Linux.pptx`: exposición de 12 diapositivas.
- `../README.md`: instalación, configuración, operación y auditoría.
- `../docs/GUIA_DEMO.md`: demostración reproducible de 15 minutos.
- `../docs/ANALISIS_TEORICO.md`: respuestas y análisis de redes.
- `../docs/PRUEBAS_OBLIGATORIAS.md`: procedimientos de los tres escenarios.
- `../docs/EVIDENCIAS.md`: inventario de las capturas incluidas en `../evidencias/`.
- `../n8n/workflows/monitor-linux-ia-avanzado.json`: flujo exportado de N8N.
- `PAQUETE_ACCESO_DOCENTE.md`: entrega cifrada del usuario y contraseña N8N.

## Cumplimiento verificado

- Nueve contenedores y tres redes Docker.
- Nueve volúmenes persistentes.
- Base MySQL con 335 000 registros.
- Nueve puntos de monitoreo.
- Dashboard de Grafana y consultas de Loki.
- Correlación N8N con Groq, validación de JSON y ejecución automática cada cinco minutos.
- Tres pruebas obligatorias, reversibles y documentadas con `ab` y `mysqlslap`.
- Hardening con UFW, Fail2ban, SSH por llave y parches automáticos.
- Repositorio sin `.env`, claves API ni credenciales reales.

## Alcance excluido

Telegram no forma parte de esta versión. El nodo permanece desactivado y se
documenta como integración futura. El recorrido evaluable termina en el JSON
estructurado y validado que devuelve Groq.

## Validación final

Desde el directorio del proyecto:

```bash
./scripts/activate-n8n-workflow.sh
./scripts/audit-delivery.sh
./scripts/verify-stack.sh
```

La entrega está publicada en:

<https://github.com/jmiguelugalde/Redes>

Para obtener una copia nueva:

```bash
git clone https://github.com/jmiguelugalde/Redes.git monitor-linux
cd monitor-linux
```
