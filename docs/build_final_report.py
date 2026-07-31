#!/usr/bin/env python3
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_DIR = Path(__file__).resolve().parents[1]
WORKSPACE_DIR = PROJECT_DIR.parent
OUT = PROJECT_DIR / "entrega" / "Informe_Final_Monitor_Linux.docx"
ARCH = PROJECT_DIR / "docs" / "arquitectura-monitor-linux.png"
EVIDENCE_DIR = PROJECT_DIR / "docs" / "evidencias"
DASHBOARD = EVIDENCE_DIR / "03-dashboard.png"
UFW = EVIDENCE_DIR / "01-ufw.png"
CONTAINERS = EVIDENCE_DIR / "02-contenedores.png"
LOKI_SSH = EVIDENCE_DIR / "04-loki-ssh.png"
N8N_WORKFLOW = EVIDENCE_DIR / "05-n8n-workflow.png"
TELEGRAM_ALERT = EVIDENCE_DIR / "06-telegram-alerta.png"

SKILL_SCRIPTS = Path("/Users/josemiguelugalderodriguez/.codex/plugins/cache/openai-primary-runtime/documents/26.730.11710/skills/documents/scripts")
sys.path.insert(0, str(SKILL_SCRIPTS))
from table_geometry import apply_table_geometry, column_widths_from_weights  # noqa: E402


BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(32, 55, 72)
MUTED = RGBColor(90, 100, 112)
LIGHT = "F4F6F9"
HEADER_FILL = "F2F4F7"
GREEN = "E2F0D9"
AMBER = "FFF2CC"
RED = "FCE4D6"
WHITE = RGBColor(255, 255, 255)


def set_cell_fill(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), color)


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_run_font(run, name="Calibri", size=11, color=None, bold=None, italic=None) -> None:
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), name)
    run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(8)
    normal.paragraph_format.line_spacing = 1.333
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    tokens = {
        "Heading 1": (16, BLUE, 18, 10),
        "Heading 2": (13, BLUE, 12, 6),
        "Heading 3": (12, DARK_BLUE, 8, 4),
    }
    for style_name, (size, color, before, after) in tokens.items():
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    for style_name in ("List Bullet", "List Number"):
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(11)
        style.paragraph_format.left_indent = Inches(0.375)
        style.paragraph_format.first_line_indent = Inches(-0.194)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.line_spacing = 1.208


def configure_page(doc: Document) -> None:
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)
    section.different_first_page_header_footer = True

    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("BCD 7212 | MONITOR LINUX")
    set_run_font(r, size=9, color=MUTED, bold=True)

    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Informe de ingeniería  |  ")
    set_run_font(r, size=9, color=MUTED)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def add_cover(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(28)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("LEAD UNIVERSITY")
    set_run_font(r, size=14, color=DARK_BLUE, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(54)
    r = p.add_run("BCD 7212 - Redes de Computadoras")
    set_run_font(r, size=12, color=MUTED)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(12)
    r = p.add_run("INFORME DE INGENIERÍA")
    set_run_font(r, size=12, color=BLUE, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("MONITOR LINUX")
    set_run_font(r, size=30, color=INK, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(70)
    r = p.add_run("Sistema de monitoreo inteligente con Docker e IA")
    set_run_font(r, size=16, color=DARK_BLUE)

    metadata = [
        ("Estudiante", "José Miguel Ugalde Rodríguez"),
        ("Docente", "Prof. Joshua Vargas Salas"),
        ("Periodo", "II Cuatrimestre 2026"),
        ("Nivel", "Correlación avanzada multi-fuente"),
        ("Estado", "Entrega completa con Telegram"),
        ("Fecha", "II Cuatrimestre 2026"),
    ]
    table = doc.add_table(rows=len(metadata), cols=2)
    for row, (label, value) in zip(table.rows, metadata):
        row.cells[0].text = label
        row.cells[1].text = value
        row.cells[0].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        row.cells[1].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_fill(row.cells[0], HEADER_FILL)
        for run in row.cells[0].paragraphs[0].runs:
            set_run_font(run, size=10.5, color=DARK_BLUE, bold=True)
        for run in row.cells[1].paragraphs[0].runs:
            set_run_font(run, size=10.5, color=INK)
    apply_table_geometry(table, column_widths_from_weights([1.3, 5.2]), indent_dxa=120)
    doc.add_page_break()


def add_toc(doc: Document) -> None:
    doc.add_heading("Contenido del informe", level=1)
    items = [
        "1. Introducción y objetivos",
        "2. Marco teórico aplicado",
        "3. Arquitectura del sistema",
        "4. Memoria de implementación",
        "5. Resultados de emulación e IA",
        "6. Análisis teórico avanzado",
        "7. Guía de instalación y auditoría",
        "8. Conclusiones",
        "9. Limitaciones y trabajo futuro",
        "Referencias",
    ]
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.style = doc.styles["Normal"]
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(7)
        r = p.add_run(item)
        set_run_font(r, size=11.5, color=INK)

    add_callout(
        doc,
        "Resultado consolidado",
        "Infraestructura, hardening, nueve puntos de monitoreo, dashboard Grafana, correlación con Groq, tres escenarios obligatorios, una prueba adicional y mensajería Telegram completados.",
        GREEN,
    )
    doc.add_page_break()


def add_callout(doc: Document, title: str, text: str, fill: str = LIGHT) -> None:
    table = doc.add_table(rows=1, cols=1)
    cell = table.cell(0, 0)
    set_cell_fill(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    set_run_font(r, size=11, color=DARK_BLUE, bold=True)
    p = cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(text)
    set_run_font(r, size=10.5, color=INK)
    apply_table_geometry(table, [9360], indent_dxa=120)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        r = p.add_run(item)
        set_run_font(r, size=11, color=INK)


def add_caption(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    set_run_font(r, size=9, color=MUTED, italic=True)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], weights: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for idx, header in enumerate(headers):
        hdr.cells[idx].text = header
        hdr.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_fill(hdr.cells[idx], HEADER_FILL)
        hdr.cells[idx].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in hdr.cells[idx].paragraphs[0].runs:
            set_run_font(run, size=9.5, color=DARK_BLUE, bold=True)
    for row_data in rows:
        row = table.add_row()
        for idx, value in enumerate(row_data):
            cell = row.cells[idx]
            cell.text = str(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT if idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            cell.paragraphs[0].paragraph_format.space_after = Pt(0)
            for run in cell.paragraphs[0].runs:
                set_run_font(run, size=9.2, color=INK)
    apply_table_geometry(table, column_widths_from_weights(weights), indent_dxa=120)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def architecture_diagram(path: Path) -> None:
    width, height = 1800, 1050
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font_candidates = [
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    ]
    regular_path = font_candidates[0] if Path(font_candidates[0]).exists() else None
    bold_path = font_candidates[1] if Path(font_candidates[1]).exists() else regular_path
    regular = ImageFont.truetype(regular_path, 28) if regular_path else ImageFont.load_default()
    small = ImageFont.truetype(regular_path, 23) if regular_path else ImageFont.load_default()
    bold = ImageFont.truetype(bold_path, 29) if bold_path else regular
    title = ImageFont.truetype(bold_path, 35) if bold_path else bold

    draw.rounded_rectangle((315, 40, 1760, 1000), radius=28, fill="#F6F8FB", outline="#315A82", width=4)
    draw.text((355, 60), "Ubuntu Server 22.04 ARM64 | 192.168.64.20", font=title, fill="#203748")

    boxes = {
        "MacBook Air M5\nNavegador + SSH": (25, 420, 285, 580, "#E8EEF5"),
        "Nginx\n80/tcp": (390, 150, 620, 265, "#DDEBF7"),
        "MySQL\n335 000 registros": (390, 340, 620, 455, "#FFF2CC"),
        "auth.log\nSSH / Fail2ban": (390, 530, 620, 645, "#FCE4D6"),
        "Filebeat": (720, 335, 900, 445, "#E2F0D9"),
        "Alloy": (970, 335, 1135, 445, "#E2F0D9"),
        "Loki": (1205, 335, 1370, 445, "#E2F0D9"),
        "Grafana\nDashboard": (1460, 280, 1695, 410, "#DDEBF7"),
        "Node Exporter\n+ textfile": (650, 705, 900, 825, "#E8EEF5"),
        "Prometheus\n9 puntos": (995, 705, 1225, 825, "#E8EEF5"),
        "N8N\nCorrelacion": (1320, 665, 1515, 785, "#F4E1F5"),
        "Groq API\nIA": (1555, 665, 1720, 785, "#F4E1F5"),
        "Telegram\nalertas": (1435, 860, 1660, 960, "#F4E1F5"),
    }

    def center(rect):
        return ((rect[0] + rect[2]) // 2, (rect[1] + rect[3]) // 2)

    def arrow(start, end, color="#607080", width_px=5, dashed=False):
        if dashed:
            x1, y1 = start
            x2, y2 = end
            steps = 14
            for i in range(0, steps, 2):
                a = i / steps
                b = min((i + 1) / steps, 1)
                draw.line((x1 + (x2-x1)*a, y1 + (y2-y1)*a, x1 + (x2-x1)*b, y1 + (y2-y1)*b), fill=color, width=width_px)
        else:
            draw.line((*start, *end), fill=color, width=width_px)
        ex, ey = end
        draw.polygon([(ex, ey), (ex-15, ey-8), (ex-15, ey+8)], fill=color)

    arrow((285, 475), (390, 205))
    arrow((285, 500), (1460, 345))
    arrow((285, 525), (1320, 725))
    arrow((620, 205), (720, 370))
    arrow((620, 395), (720, 390))
    arrow((620, 585), (720, 410))
    arrow((900, 390), (970, 390))
    arrow((1135, 390), (1205, 390))
    arrow((1370, 380), (1460, 350))
    arrow((1370, 410), (1320, 710))
    arrow((900, 765), (995, 765))
    arrow((1225, 750), (1320, 720))
    arrow((1225, 780), (1460, 390))
    arrow((1515, 725), (1555, 725))
    arrow((1415, 785), (1510, 860), dashed=True)

    for label, (x1, y1, x2, y2, fill) in boxes.items():
        draw.rounded_rectangle((x1, y1, x2, y2), radius=18, fill=fill, outline="#315A82", width=3)
        lines = label.split("\n")
        total_h = sum(draw.textbbox((0, 0), line, font=bold if i == 0 else small)[3] for i, line in enumerate(lines)) + 5 * (len(lines)-1)
        y = y1 + (y2-y1-total_h)/2
        for i, line in enumerate(lines):
            f = bold if i == 0 else small
            bbox = draw.textbbox((0, 0), line, font=f)
            x = x1 + (x2-x1-(bbox[2]-bbox[0]))/2
            draw.text((x, y), line, font=f, fill="#203748")
            y += (bbox[3]-bbox[1]) + 5

    draw.text((360, 935), "Redes Docker: frontend | backend interna | monitoring", font=regular, fill="#52616B")
    image.save(path, quality=95)


def add_intro(doc: Document) -> None:
    doc.add_heading("1. Introducción y objetivos", level=1)
    doc.add_paragraph(
        "La disponibilidad de un servidor Linux depende tanto del estado de sus recursos como de la capacidad para identificar eventos anómalos en tiempo útil. Monitor Linux responde a esta necesidad mediante una plataforma local, reproducible y sin costos de licenciamiento que recopila métricas, centraliza registros y utiliza inteligencia artificial para generar diagnósticos operativos."
    )
    doc.add_paragraph(
        "El entorno se ejecuta en una máquina virtual Ubuntu Server 22.04 ARM64 alojada en una MacBook Air M5 mediante UTM. Docker Compose administra los servicios y mantiene separadas las redes de presentación, datos y monitoreo. La solución combina Prometheus, Node Exporter, Filebeat, Grafana Alloy, Loki, Grafana, N8N y la API de Groq."
    )
    add_callout(
        doc,
        "Objetivo general",
        "Implementar un sistema funcional de monitoreo inteligente que correlacione métricas y registros de un servidor Linux, analice incidentes con IA y produzca recomendaciones técnicas verificables.",
        "DDEBF7",
    )
    doc.add_heading("1.1 Objetivos específicos", level=2)
    add_bullets(doc, [
        "Configurar Ubuntu 22.04 con controles de hardening, acceso remoto seguro y actualización automática.",
        "Desplegar un stack de observabilidad completo con Docker Compose sobre arquitectura ARM64.",
        "Monitorear conectividad, DNS, HTTP, puertos, ancho de banda, CPU, memoria, registros web, MySQL y autenticación SSH.",
        "Correlacionar métricas y logs en N8N y solicitar a Groq una respuesta JSON con gravedad, evidencia y acciones.",
        "Documentar escenarios de carga y falla con trazabilidad visual para la evaluación técnica.",
    ])
    doc.add_heading("1.2 Alcance de la entrega", level=2)
    doc.add_paragraph(
        "La infraestructura, el hardening, el almacenamiento de 335 000 registros, los nueve puntos de monitoreo, el dashboard, el análisis de IA y la notificación por Telegram se encuentran operativos. El recorrido completo evento, telemetría, correlación, Groq, validación JSON y mensajería fue verificado con una alerta real."
    )
    doc.add_page_break()


def add_theory(doc: Document) -> None:
    doc.add_heading("2. Marco teórico aplicado", level=1)
    doc.add_heading("2.1 Virtualización y contenedores", level=2)
    doc.add_paragraph(
        "La virtualización proporciona un sistema operativo Linux aislado sobre el equipo anfitrión, mientras que los contenedores comparten el núcleo del sistema virtualizado y empaquetan cada servicio con sus dependencias. Docker Compose describe de manera declarativa servicios, redes, volúmenes, puertos, variables y políticas de reinicio; esto reduce diferencias entre instalaciones y facilita la auditoría del entorno (Docker, s. f.)."
    )
    doc.add_heading("2.2 Métricas y registros", level=2)
    doc.add_paragraph(
        "Las métricas son series temporales numéricas apropiadas para representar CPU, memoria, latencia o tráfico. Prometheus aplica un modelo pull: consulta periódicamente endpoints HTTP y almacena las muestras con etiquetas. Los registros aportan contexto textual de eventos. Filebeat normaliza los registros de Nginx, MySQL y auth.log; Alloy los entrega a Loki, que permite consultarlos mediante LogQL. Grafana unifica ambas fuentes en una misma vista."
    )
    doc.add_heading("2.3 Capas y protocolos de red", level=2)
    add_table(doc, ["Elemento", "Capa predominante", "Aplicación en Monitor Linux"], [
        ["IP / ICMP", "Red", "Dirección estática, rutas y medición de latencia."],
        ["TCP", "Transporte", "Disponibilidad de 22, 80, 3000, 5678, 9090 y MySQL interno."],
        ["HTTP / REST", "Aplicación", "Scraping, health checks, interfaces y consumo de Groq."],
        ["DNS", "Aplicación", "Validación automática de resolución de nombres."],
        ["SSH", "Aplicación", "Administración remota mediante llave Ed25519."],
    ], [1.4, 1.5, 3.6])
    doc.add_heading("2.4 Inteligencia artificial y automatización", level=2)
    doc.add_paragraph(
        "N8N consulta Prometheus y Loki, aplica umbrales y construye un contexto estructurado. Cuando existe un incidente, consume la API REST compatible con OpenAI de Groq mediante HTTPS. El prompt exige un objeto JSON con gravedad, resumen, causa probable, evidencias y tres acciones recomendadas. Un nodo posterior valida el esquema antes de preparar la notificación."
    )
    doc.add_heading("2.5 Hardening del servidor", level=2)
    doc.add_paragraph(
        "El hardening reduce la superficie de ataque y limita el impacto de credenciales o servicios expuestos. En este proyecto se utiliza un usuario no-root, UFW con política de denegación entrante, Fail2ban para SSH, autenticación Ed25519, prohibición de contraseñas y root remoto, permisos restrictivos y parches automáticos diarios. Los servicios internos de MySQL, Loki y Node Exporter no publican puertos fuera de Docker."
    )
    doc.add_heading("2.6 Observabilidad basada en umbrales", level=2)
    doc.add_paragraph(
        "Un umbral convierte una medición continua en una condición operativa verificable. Monitor Linux conserva valores normales y activa reglas cuando la latencia supera 200 ms, HTTP deja de responder correctamente, un puerto crítico se cierra, el tráfico rebasa 80 Mbps, CPU o RAM se saturan o la frecuencia de errores excede la ventana definida. El uso de ventanas evita reaccionar a variaciones aisladas de muy corta duración."
    )
    doc.add_heading("2.7 Correlación multi-fuente", level=2)
    doc.add_paragraph(
        "Una alerta aislada describe un síntoma; la correlación agrega contexto para aproximarse a la causa. Por ejemplo, múltiples errores 503 con CPU y memoria normales orientan el diagnóstico hacia la configuración o la capa web, mientras que los mismos errores acompañados de CPU alta y consultas lentas señalarían agotamiento de recursos o presión de base de datos. Esta combinación es el principal valor añadido de la IA dentro del flujo."
    )
    doc.add_page_break()


def add_architecture(doc: Document) -> None:
    doc.add_heading("3. Arquitectura del sistema", level=1)
    architecture_diagram(ARCH)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(ARCH), width=Inches(6.45))
    add_caption(doc, "Figura 1. Arquitectura real implementada de Monitor Linux. Fuente: elaboración propia.")

    doc.add_heading("3.1 Flujo de métricas", level=2)
    doc.add_paragraph(
        "Node Exporter lee el host mediante montajes de solo lectura. Un recolector textfile ejecutado cada 30 segundos agrega las métricas de ping, DNS, HTTP, TCP y ancho de banda. Prometheus realiza scraping cada 15 segundos, evalúa reglas y Grafana presenta los resultados. N8N consulta la API de Prometheus para la correlación."
    )
    doc.add_heading("3.2 Flujo de registros", level=2)
    doc.add_paragraph(
        "Nginx, MySQL y el registro auth.log producen eventos. Filebeat los lee y escribe NDJSON en un volumen compartido. Grafana Alloy interpreta los campos, asigna etiquetas y utiliza la API nativa de Loki. Esta ruta conserva Filebeat como agente exigido y evita afirmar una salida directa que Filebeat no ofrece."
    )
    doc.add_page_break()
    doc.add_heading("3.3 Segmentación y exposición", level=2)
    add_table(doc, ["Servicio", "Acceso", "Control aplicado"], [
        ["Nginx", "192.168.64.20:80", "UFW limitado a 192.168.64.0/24"],
        ["Grafana", "192.168.64.20:3000", "Autenticación y red privada"],
        ["N8N", "192.168.64.20:5678", "Cuenta propietaria y red privada"],
        ["Prometheus", "192.168.64.20:9090", "Red privada de UTM"],
        ["MySQL / Loki", "Solo Docker", "Sin publicación en el host"],
    ], [1.4, 2.0, 3.1])
    doc.add_heading("3.4 Diseño de seguridad de red", level=2)
    doc.add_paragraph(
        "El acceso desde la Mac utiliza la red compartida de UTM. UFW permite las interfaces únicamente desde 192.168.64.0/24 y conserva una política predeterminada de denegación entrante. La red backend de Docker está marcada como interna, de modo que MySQL no puede ser alcanzado directamente desde la LAN. El acceso administrativo utiliza SSH por llave y Fail2ban procesa auth.log para responder a intentos repetidos."
    )
    add_bullets(doc, [
        "Frontend: Nginx publica el portal web en la interfaz privada.",
        "Backend: MySQL permanece aislado y solo atiende a servicios autorizados.",
        "Monitoring: Prometheus, Loki, Grafana, N8N y recolectores intercambian telemetría.",
    ])
    doc.add_page_break()


def add_implementation(doc: Document) -> None:
    doc.add_heading("4. Memoria de implementación", level=1)
    doc.add_heading("4.1 Entorno desplegado", level=2)
    add_table(doc, ["Elemento", "Configuración verificada"], [
        ["Equipo anfitrión", "MacBook Air M5 con UTM"],
        ["Servidor", "Ubuntu Server 22.04.5 LTS, ARM64"],
        ["Identidad", "monitoring-server / monitoradmin"],
        ["Red", "192.168.64.20/24; gateway 192.168.64.1"],
        ["Orquestación", "Docker Engine y Docker Compose"],
        ["Persistencia", "Volúmenes para MySQL, Prometheus, Loki, Grafana y N8N"],
    ], [1.8, 4.7])

    doc.add_heading("4.2 Controles de seguridad verificados", level=2)
    add_table(doc, ["Control", "Estado", "Evidencia técnica"], [
        ["Usuario no-root", "Completo", "Administración con sudo"],
        ["UFW", "Activo", "Entrada denegada; puertos permitidos solo desde la LAN"],
        ["Fail2ban", "Activo", "Jail sshd habilitada"],
        ["SSH por llave", "Completo", "Ed25519 con contraseña desactivada"],
        ["Parches automáticos", "Activo", "unattended-upgrades diario"],
        ["Redes Docker", "Completo", "backend interna; frontend y monitoring separadas"],
    ], [1.6, 1.1, 3.8])

    if UFW.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(UFW), width=Inches(6.25))
        add_caption(doc, "Figura 2. Reglas UFW limitadas a la red privada de UTM. Fuente: evidencia del entorno.")
        doc.add_heading("4.2.1 Interpretación de la evidencia", level=3)
        doc.add_paragraph(
            "La captura confirma que UFW está activo y que SSH, Nginx, Grafana, N8N y Prometheus solo aceptan tráfico originado en la subred privada 192.168.64.0/24. La base de datos no requiere una regla porque su puerto 3306 permanece dentro de Docker. Esta configuración permite la demostración desde la Mac sin exponer el servidor a otras redes."
        )

    doc.add_page_break()
    doc.add_heading("4.3 Nueve puntos de monitoreo", level=2)
    rows = [
        ["1", "Ping / latencia", ">200 ms o sin respuesta", "Operativo"],
        ["2", "Resolución DNS", "Sin respuesta", "Operativo"],
        ["3", "Health check HTTP", "Código distinto de 200 o >3 s", "Operativo"],
        ["4", "Puertos TCP críticos", "Puerto cerrado", "Operativo"],
        ["5", "Ancho de banda", ">80 Mbps", "Operativo"],
        ["6", "CPU y RAM", "CPU >85% / RAM >90%", "Operativo"],
        ["7", "Errores Nginx", ">50 errores 5xx en 5 min", "Operativo"],
        ["8", "Errores / slow queries MySQL", ">10 en 5 min", "Operativo"],
        ["9", "Intentos SSH fallidos", ">20 en 10 min", "Operativo"],
    ]
    add_table(doc, ["#", "Punto", "Umbral", "Estado"], rows, [0.45, 2.25, 2.55, 1.25])
    doc.add_heading("4.4 Obstáculos y soluciones", level=2)
    add_bullets(doc, [
        "La interfaz UTM no obtuvo DHCP durante la instalación. Se configuró Netplan con 192.168.64.20/24 y una ruta persistente.",
        "Filebeat no posee una salida oficial hacia Loki. Se implementó Filebeat → NDJSON → Alloy → Loki.",
        "La inicialización SQL falló porque generated es palabra reservada. El alias fue reemplazado y el volumen se reinicializó.",
        "Grafana rechazó un archivo de provisión con metadatos ocultos de macOS. Se eliminaron los archivos AppleDouble y se recreó el contenedor.",
        "N8N requirió un identificador UUID para importar el flujo. Se añadió el ID, se publicó con la CLI de N8N 2.x y se configuró su ejecución automática cada cinco minutos.",
        "La recuperación de autenticación en dos pasos retrasó Telegram. Una vez restablecida la cuenta, se creó un bot genérico, se configuraron token y chat ID fuera de Git y se verificó la entrega de alertas.",
    ])
    doc.add_page_break()


def add_results(doc: Document) -> None:
    doc.add_heading("5. Resultados de emulación e IA", level=1)
    doc.add_heading("5.1 Dashboard operativo", level=2)
    if DASHBOARD.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(DASHBOARD), width=Inches(6.45))
        add_caption(doc, "Figura 3. Dashboard con métricas del host, puntos de red y registros de Filebeat. Fuente: evidencia del entorno.")
    doc.add_paragraph(
        "El dashboard presenta CPU, RAM, tráfico, conectividad ICMP, latencia, DNS, HTTP, puertos críticos, ancho de banda y registros. Durante la captura, los indicadores de disponibilidad permanecían en estado OK."
    )

    doc.add_page_break()
    doc.add_heading("5.2 Escenario obligatorio 1: saturación HTTP", level=2)
    add_table(doc, ["Campo", "Resultado"], [
        ["Herramienta", "ApacheBench (ab) en contenedor transitorio ARM64"],
        ["Parámetros", "100 solicitudes; concurrencia 20 (ab -n 100 -c 20)"],
        ["Destino", "http://192.168.64.20/simulate-error"],
        ["Efecto", "Respuestas 503 registradas por Nginx y enviadas a Loki"],
        ["Detección", "100 errores 5xx en la ventana de 5 minutos; umbral 50"],
        ["IA", "Groq devolvió JSON válido con gravedad alta y tres acciones"],
        ["Resultado", "ALERTÓ - escenario completado"],
    ], [1.5, 5.0])

    add_callout(
        doc,
        "Diagnóstico generado por Groq",
        "Gravedad: alta. Se detectaron 100 errores 5xx en Nginx, todos asociados a /simulate-error. CPU 2,81%, RAM 26,77% y disco 57,29% permanecieron normales, por lo que el incidente se correlacionó con la capa web y no con agotamiento general del host. Acciones: revisar Nginx, analizar los logs y evaluar caché o balanceo de carga.",
        AMBER,
    )
    doc.add_paragraph(
        "La prueba demuestra correlación multi-fuente: el flujo no se limita a contar errores, sino que compara el evento web con las métricas del host para descartar una causa sistémica inmediata."
    )
    doc.add_page_break()

    doc.add_heading("5.3 Escenario obligatorio 2: saturación de conexiones MySQL", level=2)
    add_table(doc, ["Campo", "Resultado"], [
        ["Herramienta", "mysqlslap en contenedor transitorio ARM64"],
        ["Parámetros", "70 conexiones concurrentes; consultas de 12 s; límite temporal 40"],
        ["Protección", "Límite original 200 restaurado automáticamente al finalizar"],
        ["Efecto", "30 conexiones rechazadas con ERROR 1040 Too many connections"],
        ["Detección", "40 eventos MySQL en 5 minutos; umbral 10"],
        ["IA", "Groq devolvió JSON válido con gravedad media y tres acciones"],
        ["Resultado", "ALERTÓ - escenario completado"],
    ], [1.5, 5.0])
    add_callout(
        doc,
        "Diagnóstico generado por Groq",
        "Gravedad: media. Se detectaron 40 eventos MySQL frente a un umbral de 10. Los registros mostraron consultas controladas con 12 segundos de ejecución. La IA recomendó revisar y optimizar las consultas, ajustar el umbral para evitar falsas alarmas y continuar monitoreando el rendimiento del servidor.",
        AMBER,
    )
    doc.add_paragraph(
        "La prueba produjo rechazo real de conexiones sin dejar el servidor degradado. El uso de un límite temporal redujo el consumo de memoria de la máquina virtual y el script confirmó la restauración del valor original de 200 conexiones."
    )
    doc.add_page_break()

    doc.add_heading("5.4 Escenario obligatorio 3: caída controlada de Nginx", level=2)
    add_table(doc, ["Campo", "Resultado"], [
        ["Herramienta", "Docker Compose mediante script con recuperación automática"],
        ["Acción", "Detención temporal del contenedor monitor-nginx"],
        ["Evidencia cliente", "curl devolvió Connection refused en 192.168.64.20:80"],
        ["Métricas", "health_http = 0 y puerto_nginx_80 = 0"],
        ["Correlación", "Sin errores simultáneos de MySQL o SSH"],
        ["IA", "Groq devolvió JSON válido con gravedad alta y tres acciones"],
        ["Recuperación", "Nginx restaurado automáticamente; health check nuevamente operativo"],
        ["Resultado", "ALERTÓ - escenario completado"],
    ], [1.5, 5.0])
    add_callout(
        doc,
        "Diagnóstico generado por Groq",
        "Gravedad: alta. Fallaron simultáneamente la comprobación HTTP y el puerto 80 de Nginx. La ausencia de eventos correlacionados en MySQL y SSH permitió aislar la indisponibilidad en el servicio web. La IA recomendó validar la configuración, comprobar el estado de Nginx y revisar los registros del sistema.",
        RED,
    )
    doc.add_paragraph(
        "Este escenario validó tanto la detección como la resiliencia operativa: la falla fue visible para el cliente y para Prometheus, N8N generó el diagnóstico durante la ventana y el script recuperó el contenedor al concluir."
    )
    doc.add_page_break()

    doc.add_heading("5.5 Prueba adicional: consultas lentas MySQL", level=2)
    add_table(doc, ["Campo", "Resultado"], [
        ["Herramienta", "mysqlslap en contenedor transitorio ARM64"],
        ["Parámetros", "24 consultas; concurrencia 12; SELECT SLEEP(3)"],
        ["Duración", "6,010 segundos para el lote; dos consultas por cliente"],
        ["Detección", "24 eventos slow-query en la ventana de 5 minutos"],
        ["IA", "Groq devolvió JSON válido con gravedad media y tres acciones"],
        ["Resultado", "ALERTÓ - cuarta prueba completada"],
    ], [1.5, 5.0])
    add_callout(
        doc,
        "Diagnóstico generado por Groq",
        "Gravedad: media. Se detectaron 24 eventos MySQL con Query_time superior a tres segundos. Los registros mostraron consultas SELECT SLEEP(3) controladas. La IA recomendó revisar y optimizar consultas, validar la configuración del servidor e implementar monitoreo continuo de consultas lentas.",
        AMBER,
    )
    doc.add_paragraph(
        "La cuarta prueba complementó la saturación de conexiones: en lugar de agotar max_connections, demostró que el sistema también reconoce degradación por latencia de consultas y conserva la evidencia en Loki."
    )
    doc.add_page_break()

    doc.add_heading("5.6 Muestreo cognitivo de inteligencia artificial", level=2)
    add_table(doc, ["Escenario", "Gravedad IA", "Correlación principal"], [
        ["Errores HTTP 503", "Alta", "100 errores web con CPU, RAM y disco normales"],
        ["Saturación MySQL", "Media", "40 eventos y consultas de 12 s sobre umbral 10"],
        ["Caída de Nginx", "Alta", "Health HTTP y puerto 80 en cero, sin eventos MySQL/SSH"],
        ["Consultas lentas", "Media", "24 slow queries con Query_time superior a 3 s"],
    ], [2.0, 1.25, 3.25])
    add_callout(
        doc,
        "Validación del esquema",
        "Las cuatro respuestas incluyeron los campos obligatorios gravedad, resumen, causa_probable, evidencias y exactamente tres acciones_recomendadas. El nodo de validación rechazará cualquier respuesta que no respete esta estructura JSON.",
        GREEN,
    )
    doc.add_paragraph(
        "Las muestras muestran cuatro patrones: degradación de aplicación, presión por conexiones, indisponibilidad de servicio y consultas lentas. En todos los casos, Groq recibió exclusivamente las métricas y registros recopilados por el sistema y generó una explicación operativa sin modificar la infraestructura."
    )
    doc.add_page_break()

    doc.add_heading("5.7 Evidencias visuales complementarias", level=2)
    if CONTAINERS.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(CONTAINERS), width=Inches(6.35))
        add_caption(doc, "Figura 4. Nueve contenedores operativos mediante Docker Compose. Fuente: evidencia del entorno.")
    if N8N_WORKFLOW.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(N8N_WORKFLOW), width=Inches(6.35))
        add_caption(doc, "Figura 5. Flujo de correlación e IA importado en N8N. Fuente: evidencia del entorno.")
    doc.add_page_break()

    doc.add_heading("5.8 Observabilidad de seguridad", level=2)
    if LOKI_SSH.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(LOKI_SSH), width=Inches(6.35))
        add_caption(doc, "Figura 6. Eventos de autenticación SSH consultados en Loki. Fuente: evidencia del entorno.")
    doc.add_paragraph(
        "La consulta demuestra que auth.log forma parte del recorrido de registros. Filebeat lee el archivo del host, Alloy asigna las etiquetas y Loki permite localizar intentos fallidos de autenticación. Esta evidencia completa el noveno punto de monitoreo y conecta la observabilidad con Fail2ban."
    )
    doc.add_page_break()

    doc.add_heading("5.9 Mensajería Telegram verificada", level=2)
    if TELEGRAM_ALERT.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(TELEGRAM_ALERT), width=Inches(6.35))
        add_caption(doc, "Figura 7. Alerta real recibida en Telegram después del análisis de Groq. Fuente: evidencia del entorno.")
    doc.add_paragraph(
        "La captura confirma el cierre del recorrido de extremo a extremo. El bot recibió gravedad alta, resumen, causa probable, evidencias técnicas y exactamente tres acciones recomendadas para un incidente de 100 errores HTTP 503. El token y el chat ID permanecen fuera del repositorio."
    )
    doc.add_page_break()


def add_advanced_analysis(doc: Document) -> None:
    doc.add_heading("6. Análisis teórico avanzado", level=1)
    doc.add_heading("6.1 Viaje de un paquete mediante conmutación por paquetes", level=2)
    doc.add_paragraph(
        "Cuando el encargado abre el portal, el navegador resuelve el nombre por DNS si corresponde y solicita al sistema operativo una conexión TCP. TCP ejecuta el saludo SYN, SYN-ACK y ACK, asigna números de secuencia y divide los datos. IP agrega las direcciones de origen y destino; la tabla de rutas selecciona el gateway de la red compartida de UTM. En la red local, ARP permite conocer la dirección MAC del siguiente salto y la capa de enlace construye la trama."
    )
    doc.add_paragraph(
        "Cada router reenvía el paquete según la dirección IP destino. Los paquetes de una misma comunicación pueden seguir rutas diferentes porque la red no reserva un circuito dedicado. Al llegar al servidor, UFW evalúa origen, protocolo y puerto; Docker entrega la conexión al contenedor Nginx. La respuesta recorre el camino inverso y TCP reordena segmentos, confirma bytes y retransmite pérdidas antes de que el navegador presente la página."
    )
    add_callout(
        doc,
        "Relación con el proyecto",
        "Ping observa alcance IP; las pruebas TCP verifican puertos; HTTP valida la aplicación; Filebeat registra la solicitud; Prometheus y Loki conservan la evidencia para N8N.",
        "DDEBF7",
    )

    doc.add_heading("6.2 Acceso seguro desde una red móvil", level=2)
    doc.add_paragraph(
        "Un ingeniero móvil no debería alcanzar SSH, Grafana o N8N mediante port forwarding abierto. La alternativa recomendada es una VPN o un servicio Zero Trust con un túnel saliente, TLS, autenticación multifactor, autorización por identidad y auditoría. El servidor establece la conexión hacia el proveedor, por lo que no necesita exponer puertos administrativos a Internet."
    )
    doc.add_paragraph(
        "Las redes móviles usan direcciones dinámicas y, con frecuencia, CGNAT. La dirección del teléfono puede cambiar y no funciona como identidad estable. La arquitectura debe autenticar al usuario y al dispositivo, tolerar reconexiones, usar DNS y renovar sesiones cifradas. Un túnel saliente también reduce la dependencia de una IP pública fija en el servidor."
    )

    doc.add_heading("6.3 QoS para multimedia y videoconferencia", level=2)
    doc.add_paragraph(
        "La voz y el video en tiempo real requieren capacidad suficiente, latencia baja, jitter controlado y pocas pérdidas. Como objetivos iniciales de ingeniería se proponen menos de 150 ms de latencia de ida para voz interactiva, jitter inferior a 30 ms y pérdida menor al 1 %, sujetos a validación mediante mediciones reales."
    )
    add_bullets(doc, [
        "Clasificar tráfico mediante DSCP y priorizar voz con colas de baja latencia.",
        "Dimensionar enlaces para flujos simultáneos y conservar margen durante picos.",
        "Aplicar control de tráfico a respaldos o sincronizaciones no críticas.",
        "Monitorear RTT, pérdida, jitter y ancho de banda por interfaz y aplicación.",
        "Usar buffers de jitter con prudencia: reducen variación, pero agregan retardo.",
    ])

    doc.add_heading("6.4 Preguntas de investigación integradas", level=2)
    add_table(doc, ["Pregunta", "Respuesta aplicada"], [
        ["¿Qué es hardening?", "Reducción de superficie de ataque mediante privilegios mínimos, parches, filtrado, autenticación fuerte y auditoría."],
        ["¿En qué capa opera UFW?", "Filtra principalmente información de capas 3 y 4: direcciones IP, protocolos y puertos TCP/UDP."],
        ["¿Ventaja de Docker Compose?", "Reproducibilidad declarativa de nueve servicios, redes, volúmenes, dependencias y health checks."],
        ["¿Cómo funciona Prometheus?", "Modelo pull por HTTP cada 15 segundos hacia endpoints de métricas."],
        ["¿Qué es una API REST?", "Interfaz HTTP con representaciones JSON; N8N la utiliza para consumir Groq."],
        ["¿Carga frente a estrés?", "Carga valida demanda prevista; estrés excede capacidad para identificar degradación y recuperación."],
        ["¿Por qué afecta un query sin índice?", "Puede recorrer muchas filas, aumentar E/S y retener conexiones por más tiempo."],
        ["¿Cómo afecta saturar TCP?", "Agota sockets y memoria; MySQL rechaza sesiones al alcanzar max_connections."],
    ], [2.15, 4.35])
    doc.add_page_break()


def add_setup_guide(doc: Document) -> None:
    doc.add_heading("7. Guía de instalación y auditoría", level=1)
    doc.add_heading("7.1 Requisitos", level=2)
    add_bullets(doc, [
        "Ubuntu Server 22.04 ARM64 o AMD64 con al menos 4 CPU, 6 GB de RAM y 60 GB de disco.",
        "Docker Engine, Docker Compose v2, Git, curl y OpenSSL. El contenedor de pruebas incorpora ApacheBench y mysqlslap.",
        "Puertos privados 80, 3000, 5678 y 9090 disponibles.",
        "Claves válidas de Groq y Telegram almacenadas únicamente en .env.",
    ])
    doc.add_heading("7.2 Instalación reproducible", level=2)
    add_table(doc, ["Paso", "Comando o acción"], [
        ["1", "git clone https://github.com/jmiguelugalde/Redes.git monitor-linux && cd monitor-linux"],
        ["2", "cp .env.example .env && ./scripts/init-env.sh"],
        ["3", "Completar GROQ_API_KEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID y MONITOR_HOST_IP en .env"],
        ["4", "docker compose config --quiet && docker compose pull"],
        ["5", "docker compose up -d"],
        ["6", "sudo ./scripts/install-host-monitoring.sh"],
        ["7", "docker compose up -d --no-deps --force-recreate node-exporter"],
        ["8", "Ejecutar activate-n8n-workflow.sh para importar y publicar el flujo"],
        ["9", "./scripts/audit-delivery.sh && ./scripts/verify-stack.sh"],
    ], [0.65, 5.85])
    doc.add_heading("7.3 Interfaces", level=2)
    add_table(doc, ["Servicio", "Dirección", "Función"], [
        ["Nginx", "http://192.168.64.20", "Portal y generación de registros"],
        ["Grafana", "http://192.168.64.20:3000", "Dashboard y Explore"],
        ["Prometheus", "http://192.168.64.20:9090", "PromQL, targets y alertas"],
        ["N8N", "http://192.168.64.20:5678", "Correlación, Groq y Telegram"],
    ], [1.2, 2.35, 2.95])
    doc.add_heading("7.4 Criterios de aceptación", level=2)
    add_bullets(doc, [
        "Los nueve contenedores aparecen Up y MySQL/Nginx muestran estado healthy.",
        "El endpoint /health devuelve JSON con status ok.",
        "Prometheus responde Ready y la consulta up contiene los targets esperados.",
        "MySQL devuelve 335 000 filas en monitor_linux.formulas.",
        "Grafana muestra métricas y registros; N8N devuelve un JSON válido de Groq ante un evento controlado.",
        "El flujo avanzado aparece publicado y su disparador lo ejecuta automáticamente cada cinco minutos.",
        "El bot de Telegram recibe la alerta validada con gravedad, evidencia y acciones.",
        "La credencial docente de N8N se entrega cifrada y fuera del repositorio público.",
    ])
    doc.add_page_break()


def add_conclusions(doc: Document) -> None:
    doc.add_heading("8. Conclusiones", level=1)
    doc.add_paragraph(
        "Monitor Linux demuestra que una plataforma gratuita y local puede integrar administración de sistemas, redes, seguridad, observabilidad y automatización inteligente. Docker Compose permitió reproducir nueve componentes con aislamiento y persistencia; Prometheus y Loki proporcionaron fuentes complementarias; N8N y Groq transformaron telemetría técnica en diagnósticos estructurados."
    )
    doc.add_paragraph(
        "Los tres escenarios obligatorios y la prueba adicional produjeron condiciones diferentes y verificables: degradación HTTP, agotamiento controlado de conexiones MySQL, indisponibilidad de Nginx y consultas lentas. La correlación evitó interpretar todos los síntomas de la misma manera y generó acciones acordes con la evidencia disponible."
    )
    doc.add_paragraph(
        "La práctica también evidenció que la seguridad y la operación no pueden separarse. UFW, Fail2ban, SSH por llave, redes internas y actualizaciones automáticas reducen el riesgo, mientras que los logs y métricas permiten detectar fallas y reconstruir su contexto."
    )
    doc.add_heading("8.1 Conclusión individual", level=2)
    doc.add_paragraph(
        "José Miguel Ugalde Rodríguez: la implementación permitió convertir conceptos de las capas de red, transporte y aplicación en controles y mediciones observables. Los obstáculos de DHCP, arquitectura ARM64, provisión de Grafana, sintaxis SQL y compatibilidad Filebeat-Loki reforzaron la importancia de validar cada integración con evidencia y de diseñar procedimientos de recuperación antes de ejecutar pruebas de estrés."
    )
    add_callout(
        doc,
        "Cumplimiento de objetivos",
        "Se configuró el servidor, se desplegó el stack, se centralizaron métricas y registros, se integraron Groq y Telegram, se ejecutaron cuatro pruebas y se dejó una guía reproducible con evidencia verificable.",
        GREEN,
    )
    doc.add_page_break()


def add_pending(doc: Document) -> None:
    doc.add_heading("9. Limitaciones y trabajo futuro", level=1)
    add_table(doc, ["Elemento", "Estado y tratamiento"], [
        ["Supresión de duplicados", "La mensajería funciona; una mejora futura es evitar alertas repetidas durante una misma ventana."],
        ["Acceso remoto", "La evaluación se realiza en la red privada de UTM; un túnel Zero Trust es una mejora futura."],
        ["TLS público", "No se publica el entorno en Internet. Para producción se requiere dominio, certificado y terminación HTTPS."],
        ["Escalabilidad", "El despliegue es de un solo nodo; alta disponibilidad requeriría réplicas y almacenamiento distribuido."],
    ], [1.65, 4.85])
    add_callout(
        doc,
        "Entrega cerrada de extremo a extremo",
        "Los tres escenarios obligatorios, la cuarta prueba, los cuatro diagnósticos, la alerta Telegram, la guía de instalación, el análisis teórico, el repositorio auditable, el informe y la presentación quedan preparados.",
        GREEN,
    )


def add_references(doc: Document) -> None:
    doc.add_heading("Referencias", level=1)
    refs = [
        "Canonical. (s. f.). Ubuntu Server security. https://documentation.ubuntu.com/server/explanation/security/",
        "Docker, Inc. (s. f.). Docker Compose documentation. https://docs.docker.com/compose/",
        "Elastic. (s. f.). Filebeat overview. https://www.elastic.co/guide/en/beats/filebeat/current/filebeat-overview.html",
        "Grafana Labs. (s. f.). Grafana Loki documentation. https://grafana.com/docs/loki/latest/",
        "Groq, Inc. (s. f.). GroqCloud documentation. https://console.groq.com/docs/overview",
        "n8n GmbH. (s. f.). n8n documentation. https://docs.n8n.io/",
        "Prometheus Authors. (s. f.). Overview of Prometheus. https://prometheus.io/docs/introduction/overview/",
        "Internet Engineering Task Force. (1998). RFC 2475: An architecture for differentiated services. https://www.rfc-editor.org/rfc/rfc2475",
        "Internet Engineering Task Force. (2003). RFC 3550: RTP: A transport protocol for real-time applications. https://www.rfc-editor.org/rfc/rfc3550",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)
        p.paragraph_format.space_after = Pt(8)
        r = p.add_run(ref)
        set_run_font(r, size=10.5, color=INK)


def build() -> None:
    doc = Document()
    configure_styles(doc)
    configure_page(doc)
    add_cover(doc)
    add_toc(doc)
    add_intro(doc)
    add_theory(doc)
    add_architecture(doc)
    add_implementation(doc)
    add_results(doc)
    add_advanced_analysis(doc)
    add_setup_guide(doc)
    add_conclusions(doc)
    add_pending(doc)
    add_references(doc)
    doc.core_properties.title = "Informe de ingeniería - Monitor Linux"
    doc.core_properties.subject = "Sistema de monitoreo inteligente con Docker e IA"
    doc.core_properties.author = "José Miguel Ugalde Rodríguez"
    doc.core_properties.keywords = "Monitor Linux, Docker, Prometheus, Loki, Grafana, N8N, Groq"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
