# Entrega final de Monitor Linux

## Artefactos principales

- `Informe_Final_Monitor_Linux.docx`: informe de ingeniería de 23 páginas.
- `Presentacion_Final_Monitor_Linux.pptx`: exposición de 12 diapositivas.
- `../README.md`: instalación, configuración, operación y auditoría.
- `../docs/GUIA_DEMO.md`: demostración reproducible de 15 minutos.
- `../docs/ANALISIS_TEORICO.md`: respuestas y análisis de redes.
- `../docs/PRUEBAS_OBLIGATORIAS.md`: procedimientos de los tres escenarios.
- `../n8n/workflows/monitor-linux-ia-avanzado.json`: flujo exportado de N8N.

## Cumplimiento verificado

- Nueve contenedores y tres redes Docker.
- Nueve volúmenes persistentes.
- Base MySQL con 335 000 registros.
- Nueve puntos de monitoreo.
- Dashboard de Grafana y consultas de Loki.
- Correlación N8N con Groq y validación de JSON.
- Tres pruebas obligatorias, reversibles y documentadas.
- Hardening con UFW, Fail2ban, SSH por llave y parches automáticos.
- Repositorio sin `.env`, claves API ni credenciales reales.

## Alcance excluido

Telegram no forma parte de esta versión. El nodo permanece desactivado y se
documenta como integración futura. El recorrido evaluable termina en el JSON
estructurado y validado que devuelve Groq.

## Validación final

Desde el directorio del proyecto:

```bash
./scripts/audit-delivery.sh
./scripts/verify-stack.sh
```

El repositorio local quedó inicializado en la rama `main` y con la entrega
preparada en el área de staging. La publicación remota requiere únicamente la
identidad Git del propietario y la URL de su repositorio de GitHub:

```bash
git config user.name "NOMBRE DEL PROPIETARIO"
git config user.email "CORREO DE GITHUB"
git commit -m "Entrega final de Monitor Linux"
git remote add origin URL_DEL_REPOSITORIO
git push -u origin main
```
