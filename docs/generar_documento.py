"""Genera el documento del proyecto (PDF) y el CSV de historias de usuario para importar en Jira.

Uso:
    1. Complete NOMBRE y MATRICULA abajo.
    2. python docs/capturas.py          (opcional: regenera capturas de evidencia)
    3. python docs/generar_documento.py

Salida: docs/Proyecto_Final_BiblioGestor.pdf y docs/jira_historias.csv
Formato pedido: Calibri 11, títulos Calibri Light 16, interlineado sencillo, párrafos justificados, hojas numeradas.
Nota: por la regla de entrega, el PDF NO incluye enlaces; los links van en "Texto en línea" de la plataforma.
"""
import csv
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether, PageBreak, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

# ======================= DATOS DEL ESTUDIANTE (complete antes de generar) =======================
NOMBRE = "Arian Ernesto Romero Piron"
MATRICULA = "2025-0896"
INSTITUCION = "Instituto Tecnológico de Las Américas (ITLA)"
ASIGNATURA = "Programación III"
DOCENTE = "Kelyn Tejada"
FECHA = date.today()
# ================================================================================================

DOCS = Path(__file__).resolve().parent
EVID = DOCS / "evidencias"
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()

# ---------------------------------- Fuentes y estilos ----------------------------------
FUENTES = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Calibri", str(FUENTES / "calibri.ttf")))
pdfmetrics.registerFont(TTFont("Calibri-Bold", str(FUENTES / "calibrib.ttf")))
pdfmetrics.registerFont(TTFont("Calibri-Italic", str(FUENTES / "calibrii.ttf")))
pdfmetrics.registerFont(TTFont("Calibri-BoldItalic", str(FUENTES / "calibriz.ttf")))
pdfmetrics.registerFont(TTFont("CalibriLight", str(FUENTES / "calibril.ttf")))
pdfmetrics.registerFontFamily("Calibri", normal="Calibri", bold="Calibri-Bold",
                              italic="Calibri-Italic", boldItalic="Calibri-BoldItalic")

AZUL = colors.HexColor("#1F3864")
CUERPO = ParagraphStyle("cuerpo", fontName="Calibri", fontSize=11, leading=13.4, alignment=TA_JUSTIFY, spaceAfter=6)
VINETA = ParagraphStyle("vineta", parent=CUERPO, leftIndent=14, bulletIndent=4, spaceAfter=3)
H1 = ParagraphStyle("h1", fontName="CalibriLight", fontSize=16, leading=19.5, textColor=AZUL, spaceBefore=6, spaceAfter=8, keepWithNext=1)
H2 = ParagraphStyle("h2", fontName="CalibriLight", fontSize=16, leading=19.5, textColor=AZUL, spaceBefore=10, spaceAfter=6, keepWithNext=1,
                    leftIndent=0)
CELDA = ParagraphStyle("celda", fontName="Calibri", fontSize=10, leading=12, alignment=TA_LEFT)
CELDA_N = ParagraphStyle("celdan", parent=CELDA, fontName="Calibri-Bold", textColor=colors.white)
PIE = ParagraphStyle("pie", parent=CUERPO, fontName="Calibri-Italic", fontSize=10, alignment=TA_CENTER)
PORTADA = ParagraphStyle("portada", fontName="Calibri", fontSize=14, leading=18, alignment=TA_CENTER)
PORTADA_T = ParagraphStyle("portadat", fontName="CalibriLight", fontSize=26, leading=32, alignment=TA_CENTER, textColor=AZUL)


def p(texto):
    return Paragraph(texto, CUERPO)


def vinetas(items):
    return [Paragraph(i, VINETA, bulletText="•") for i in items]


def tabla(encabezados, filas, anchos):
    datos = [[Paragraph(h, CELDA_N) for h in encabezados]] + \
            [[Paragraph(str(c), CELDA) for c in fila] for fila in filas]
    t = Table(datos, colWidths=[a * cm for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#8EA9DB")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EEF3FA")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return [t, Spacer(1, 8)]


def imagen(nombre, pie, ancho_cm=15.5):
    ruta = EVID / nombre
    if not ruta.exists():
        return [p(f"<i>[Falta la captura {nombre}: ejecute python docs/capturas.py]</i>")]
    img = Image(str(ruta))
    escala = ancho_cm * cm / img.imageWidth
    img.drawWidth, img.drawHeight = img.imageWidth * escala, img.imageHeight * escala
    if img.drawHeight > 17 * cm:  # capturas muy largas
        escala = 17 * cm / img.imageHeight
        img.drawWidth, img.drawHeight = img.imageWidth * escala, img.imageHeight * escala
    return [KeepTogether([img, Paragraph(pie, PIE)]), Spacer(1, 6)]


class Doc(BaseDocTemplate):
    def __init__(self, ruta):
        super().__init__(str(ruta), pagesize=LETTER, leftMargin=2.5 * cm, rightMargin=2.5 * cm,
                         topMargin=2.5 * cm, bottomMargin=2.5 * cm, title="Proyecto Final - BiblioGestor",
                         author=NOMBRE)
        marco = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate("portada", [marco]),
                               PageTemplate("normal", [marco], onPage=self.numerar)])

    @staticmethod
    def numerar(canv, doc):
        canv.setFont("Calibri", 10)
        canv.drawRightString(LETTER[0] - 2.5 * cm, 1.4 * cm, f"Página {doc.page}")
        canv.drawString(2.5 * cm, 1.4 * cm, "BiblioGestor — Proyecto Final Programación III")

    def afterFlowable(self, f):
        if isinstance(f, Paragraph) and f.style.name in ("h1", "h2"):
            nivel = 0 if f.style.name == "h1" else 1
            texto = f.getPlainText()
            clave = f"h{id(f)}"
            self.canv.bookmarkPage(clave)
            self.notify("TOCEntry", (nivel, texto, self.page, clave))


# ---------------------------------------- Contenido ----------------------------------------
EPICAS = [
    ("EP-01", "Gestión de usuarios y seguridad", "Registro, inicio y cierre de sesión, protección de rutas.", "HU-01, HU-02"),
    ("EP-02", "Gestión del catálogo", "Registro, edición, eliminación y búsqueda de libros, ejemplares, alertas y exportación.",
     "HU-03, HU-04, HU-05, HU-06, HU-07, HU-09, HU-11"),
    ("EP-03", "Préstamos y devoluciones", "Préstamo de libros con control de disponibilidad, seguimiento y devolución.", "HU-08, HU-10"),
]

# (id, título, épica, rol, quiero, para, criterios, puntos, prioridad, sprint)
HISTORIAS = [
    ("HU-01", "Registro de usuario", "EP-01", "bibliotecario", "registrar una cuenta con usuario y contraseña",
     "que solo el personal autorizado use el sistema",
     ["El usuario debe tener al menos 3 caracteres y la contraseña al menos 6.",
      "No se permite registrar un usuario que ya existe; se muestra un mensaje de error.",
      "La contraseña se guarda cifrada (hash), nunca en texto plano.",
      "Al registrarse correctamente se redirige al inicio de sesión con un mensaje de confirmación."], 3, "Alta", 1),
    ("HU-02", "Inicio y cierre de sesión", "EP-01", "bibliotecario", "iniciar y cerrar sesión",
     "acceder a las funciones del sistema de forma segura",
     ["Con credenciales válidas se accede al catálogo y se muestra el nombre del usuario.",
      "Con credenciales inválidas se muestra “Usuario o contraseña incorrectos”.",
      "Las páginas internas redirigen al inicio de sesión si no hay sesión activa.",
      "Al cerrar sesión no se puede volver a las páginas internas sin iniciar sesión."], 3, "Alta", 1),
    ("HU-03", "Registrar libro", "EP-02", "bibliotecario", "registrar libros con código, título, autor, categoría y ejemplares",
     "tener el catálogo de la biblioteca en el sistema",
     ["Código, título, autor y categoría son obligatorios.",
      "La cantidad de ejemplares debe ser un número entero no negativo.",
      "No se permiten dos libros con el mismo código.",
      "Si no se indica el mínimo para la alerta, se asigna 1 por defecto."], 5, "Alta", 1),
    ("HU-04", "Editar libro", "EP-02", "bibliotecario", "modificar los datos de un libro",
     "corregir errores o actualizar la edición",
     ["El formulario se muestra con los datos actuales del libro.",
      "Se aplican las mismas validaciones que al registrar.",
      "Al guardar se muestra “Libro actualizado” y el cambio se refleja en el catálogo."], 3, "Media", 1),
    ("HU-05", "Eliminar libro", "EP-02", "bibliotecario", "eliminar libros dados de baja",
     "mantener el catálogo actualizado",
     ["Se solicita confirmación antes de eliminar.",
      "Un libro con préstamos registrados no se puede eliminar (se conserva el historial).",
      "Al eliminar se muestra “Libro eliminado” y desaparece del catálogo."], 2, "Media", 1),
    ("HU-06", "Buscar libros", "EP-02", "estudiante o bibliotecario", "buscar libros por título, autor, código o categoría",
     "saber rápidamente si la biblioteca lo tiene",
     ["La búsqueda acepta coincidencias parciales y no distingue mayúsculas de minúsculas.",
      "Si no hay resultados se muestra “No hay libros”.",
      "Con la búsqueda vacía se muestra todo el catálogo."], 2, "Media", 1),
    ("HU-07", "Agregar ejemplares", "EP-02", "bibliotecario", "agregar los ejemplares nuevos que llegan de un libro",
     "que la disponibilidad esté actualizada",
     ["La cantidad debe ser un entero mayor que 0.",
      "Los ejemplares disponibles aumentan exactamente en la cantidad indicada.",
      "Se muestra un mensaje con los ejemplares agregados."], 3, "Alta", 2),
    ("HU-08", "Registrar préstamo", "EP-03", "bibliotecario", "prestar un libro a un lector por un plazo determinado",
     "llevar control de quién tiene cada libro y cuándo debe devolverlo",
     ["Solo se listan libros con ejemplares disponibles.",
      "El nombre del lector es obligatorio y el plazo debe ser de 1 a 30 días.",
      "La fecha de devolución se calcula como la fecha de hoy más el plazo.",
      "Si no hay ejemplares, el préstamo se rechaza y la disponibilidad no cambia.",
      "Al registrar el préstamo se descuenta un ejemplar y se muestra la fecha de devolución."], 8, "Alta", 2),
    ("HU-09", "Alerta de pocos ejemplares", "EP-02", "bibliotecario", "ver qué libros tienen pocos ejemplares disponibles",
     "adquirir más copias de los más solicitados",
     ["Un libro tiene pocos ejemplares cuando su disponibilidad es menor o igual al mínimo.",
      "En el catálogo aparece un aviso con el título y la cantidad de cada libro en esa situación.",
      "Las filas de esos libros se resaltan; si no hay ninguno, no aparece el aviso."], 3, "Media", 2),
    ("HU-10", "Préstamos activos y devolución", "EP-03", "bibliotecario", "ver los préstamos activos y registrar las devoluciones",
     "saber qué libros están vencidos y recuperarlos",
     ["Se listan los préstamos no devueltos con libro, lector, fecha de préstamo y de devolución.",
      "Los préstamos cuya fecha de devolución ya pasó se marcan como “Vencido” y se resaltan.",
      "Se muestra la cantidad de préstamos activos y vencidos.",
      "Al devolver, el préstamo sale de la lista y el libro recupera un ejemplar; no se puede devolver dos veces."], 5, "Alta", 2),
    ("HU-11", "Exportar catálogo a CSV", "EP-02", "coordinador académico", "descargar el catálogo en un archivo CSV",
     "abrirlo en Excel y hacer inventarios o informes",
     ["El archivo se descarga con el nombre catalogo.csv.",
      "Incluye código, título, autor, categoría, ejemplares y mínimo.",
      "Los acentos se ven correctamente al abrirlo en Excel (UTF-8 con BOM)."], 2, "Baja", 2),
]

RF = [
    ("RF-01", "Registrar usuarios con contraseña cifrada.", "HU-01"),
    ("RF-02", "Autenticar usuarios y proteger las rutas internas.", "HU-02"),
    ("RF-03", "Registrar libros validando los datos.", "HU-03"),
    ("RF-04", "Editar los datos de un libro.", "HU-04"),
    ("RF-05", "Eliminar libros sin préstamos asociados.", "HU-05"),
    ("RF-06", "Buscar libros por título, autor, código o categoría.", "HU-06"),
    ("RF-07", "Agregar ejemplares a un libro.", "HU-07"),
    ("RF-08", "Registrar préstamos que descuentan ejemplares y calculan la fecha de devolución.", "HU-08"),
    ("RF-09", "Alertar los libros con ejemplares iguales o menores al mínimo.", "HU-09"),
    ("RF-10", "Listar préstamos activos, marcar vencidos y registrar devoluciones.", "HU-10"),
    ("RF-11", "Exportar el catálogo a CSV.", "HU-11"),
]
RNF = [
    ("RNF-01", "Seguridad", "Contraseñas almacenadas con hash (scrypt/PBKDF2 de Werkzeug); sesiones firmadas.", "HU-01, HU-02"),
    ("RNF-02", "Rendimiento", "Cada página responde en menos de 2 segundos con 5,000 libros en un equipo de oficina.", "HU-06, HU-10"),
    ("RNF-03", "Usabilidad", "Interfaz en español, mensajes claros de éxito y error, uso sin capacitación previa.", "Todas"),
    ("RNF-04", "Portabilidad", "Funciona en Windows, Linux y macOS con Python 3.11+ y en Edge, Chrome y Firefox.", "Todas"),
    ("RNF-05", "Integridad", "No se permiten ejemplares negativos, devoluciones dobles ni eliminar libros con préstamos.", "HU-05, HU-08, HU-10"),
    ("RNF-06", "Mantenibilidad", "Código versionado en Git; reglas de negocio en funciones puras probadas.", "Todas"),
    ("RNF-07", "Calidad", "100 % de las pruebas automatizadas aprobadas antes de cada entrega (CI en GitHub Actions).", "Todas"),
]

TAREAS = [
    ("T-01", "Crear repositorio, estructura del proyecto y entorno Python", "Todas", 2, 1),
    ("T-02", "Diseñar el modelo de datos (usuarios, libros, préstamos) en SQLite", "Todas", 2, 1),
    ("T-03", "Plantilla base HTML/CSS y navegación", "Todas", 3, 1),
    ("T-04", "Registro de usuario con hash de contraseña", "HU-01", 3, 1),
    ("T-05", "Inicio/cierre de sesión y protección de rutas", "HU-02", 3, 1),
    ("T-06", "Función de validación de libro + formulario de registro", "HU-03", 4, 1),
    ("T-07", "Edición de libro", "HU-04", 2, 1),
    ("T-08", "Eliminación con confirmación y regla de préstamos", "HU-05", 2, 1),
    ("T-09", "Búsqueda en el catálogo", "HU-06", 2, 1),
    ("T-10", "Pruebas unitarias y de integración del Sprint 1", "HU-01 a HU-06", 4, 1),
    ("T-11", "Agregar ejemplares", "HU-07", 2, 2),
    ("T-12", "Cálculo de plazo, registro de préstamo y descuento de ejemplar", "HU-08", 5, 2),
    ("T-13", "Alerta y resaltado de pocos ejemplares", "HU-09", 2, 2),
    ("T-14", "Listado de préstamos activos, vencidos y devolución", "HU-10", 4, 2),
    ("T-15", "Exportación CSV del catálogo", "HU-11", 2, 2),
    ("T-16", "Pruebas de integración del Sprint 2", "HU-07 a HU-11", 3, 2),
    ("T-17", "Prueba E2E con Playwright del flujo completo", "Todas", 4, 2),
    ("T-18", "Integración continua en GitHub Actions y reporte HTML", "Todas", 2, 2),
    ("T-19", "Documentación, evidencias y video demostrativo", "Todas", 6, "Cierre"),
]


def construir():
    salida = DOCS / "Proyecto_Final_BiblioGestor.pdf"
    doc = Doc(salida)
    E = []
    fecha_txt = f"{FECHA.day} de {MESES[FECHA.month - 1]} de {FECHA.year}"

    # ---------------- Portada ----------------
    E += [Spacer(1, 2.5 * cm), Paragraph(INSTITUCION, PORTADA), Spacer(1, 6),
          Paragraph(f"Asignatura: {ASIGNATURA}", PORTADA), Spacer(1, 3 * cm),
          Paragraph("Proyecto Final", PORTADA), Spacer(1, 10),
          Paragraph("BiblioGestor: Sistema Web de Gestión de Biblioteca Escolar", PORTADA_T), Spacer(1, 3 * cm),
          Paragraph(f"<b>Estudiante:</b> {NOMBRE}", PORTADA), Spacer(1, 4),
          Paragraph(f"<b>Matrícula:</b> {MATRICULA}", PORTADA), Spacer(1, 4),
          Paragraph(f"<b>Docente:</b> {DOCENTE}", PORTADA), Spacer(1, 4),
          Paragraph(f"<b>Fecha:</b> {fecha_txt}", PORTADA)]
    from reportlab.platypus.doctemplate import NextPageTemplate
    E += [NextPageTemplate("normal"), PageBreak()]

    # ---------------- Índice ----------------
    E.append(Paragraph("Índice", ParagraphStyle("indice", parent=H1)))
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle("t0", fontName="Calibri-Bold", fontSize=11, leading=15, leftIndent=0),
                       ParagraphStyle("t1", fontName="Calibri", fontSize=11, leading=14, leftIndent=18)]
    toc.dotsMinLevel = 0
    E += [toc, PageBreak()]

    # ---------------- 1. Introducción ----------------
    E.append(Paragraph("1. Introducción", H1))
    E.append(p("Muchas bibliotecas escolares y de liceos de la República Dominicana todavía controlan sus libros "
               "y préstamos en cuadernos u hojas de cálculo. Esto provoca que no se sepa qué libros están disponibles, "
               "quién tiene cada ejemplar ni cuáles préstamos están vencidos, y que muchos libros nunca regresen. "
               "Este documento presenta <b>BiblioGestor</b>, un sistema web sencillo que resuelve ese problema, "
               "desarrollado aplicando la metodología ágil Scrum."))
    E.append(p("El documento está organizado en cuatro partes: la estrategia de trabajo (planificación del proyecto "
               "y definición del primer release), la aplicación de Scrum (tareas, equipo, herramientas, épicas, "
               "ceremonias e historias de usuario), el plan de pruebas (incluida la automatización con evidencias) "
               "y la demostración del incremento entregado, seguidos de las conclusiones y la bibliografía."))

    # ---------------- 2. Estrategia de trabajo ----------------
    E.append(Paragraph("2. Estrategia de trabajo (planificación)", H1))
    E.append(Paragraph("2.1 Nombre del proyecto de software", H2))
    E.append(p("<b>BiblioGestor: Sistema Web de Gestión de Biblioteca Escolar.</b> El nombre une “biblio” "
               "(biblioteca) con “gestor”, porque el sistema administra el catálogo de libros, sus ejemplares y "
               "los préstamos a los lectores."))

    E.append(Paragraph("2.2 Tecnología a aplicar", H2))
    E += tabla(["Área", "Herramienta / lenguaje", "Uso en el proyecto"], [
        ("Lenguaje", "Python 3.13", "Lógica del servidor y pruebas automatizadas."),
        ("Framework web", "Flask 3.1 + Jinja2", "Rutas, sesiones, plantillas HTML."),
        ("Base de datos", "SQLite 3", "Almacenamiento de usuarios, libros y préstamos sin instalar servidor."),
        ("Interfaz", "HTML5 y CSS3", "Pantallas responsivas en español."),
        ("Seguridad", "Werkzeug security", "Hash de contraseñas y sesiones firmadas."),
        ("Pruebas", "pytest, Playwright, pytest-html", "Pruebas unitarias, de integración, E2E y reporte HTML."),
        ("Control de versiones", "Git y GitHub", "Repositorio del código."),
        ("Integración continua", "GitHub Actions", "Ejecuta todas las pruebas en cada push."),
        ("Gestión ágil", "Jira Software (Scrum)", "Backlog, épicas, historias, sprints."),
        ("Editor", "Visual Studio Code", "Desarrollo y depuración."),
    ], [3.2, 4.3, 8.5])

    E.append(Paragraph("2.3 Objetivo del proyecto", H2))
    E.append(p("<b>Objetivo general:</b> desarrollar un sistema web que permita a una biblioteca escolar controlar su "
               "catálogo de libros y sus préstamos de forma confiable, reduciendo las pérdidas de libros y el tiempo "
               "dedicado a buscar información."))
    E.append(p("<b>Objetivos específicos:</b>"))
    E += vinetas(["Mantener un catálogo actualizado con la disponibilidad real de ejemplares.",
                  "Registrar préstamos validando disponibilidad y calculando la fecha de devolución.",
                  "Identificar los préstamos vencidos y registrar las devoluciones.",
                  "Avisar los libros con pocos ejemplares disponibles.",
                  "Garantizar la calidad del software mediante pruebas automatizadas integradas al desarrollo."])

    E.append(Paragraph("2.4 Alcance del proyecto", H2))
    E.append(p("<b>Incluye (primer release):</b> gestión de usuarios (bibliotecarios) con inicio de sesión; registro, "
               "edición, eliminación y búsqueda de libros; agregar ejemplares; préstamos con plazo y fecha de "
               "devolución; listado de préstamos activos con marca de vencidos y registro de devoluciones; alerta de "
               "pocos ejemplares y exportación del catálogo a CSV. Funciona para una biblioteca desde el navegador."))
    E.append(p("<b>No incluye:</b> registro de lectores con carné, reservas en línea por parte de los estudiantes, "
               "multas por atraso, notificaciones por correo, múltiples bibliotecas o sedes, roles con permisos "
               "diferenciados ni aplicación móvil. Estos puntos quedan para releases futuros."))

    E.append(Paragraph("2.5 Cronograma del proyecto", H2))
    E += tabla(["#", "Actividad", "Inicio", "Fin", "Responsable"], [
        (1, "Sprint 0: visión, alcance, backlog inicial y épicas", "02/11/2026", "06/11/2026", "Product Owner"),
        (2, "Configuración de Jira, repositorio y entorno", "05/11/2026", "06/11/2026", "Scrum Master / Desarrollador"),
        (3, "Sprint 1: usuarios y gestión del catálogo (HU-01 a HU-06)", "09/11/2026", "20/11/2026", "Equipo de desarrollo"),
        (4, "Pruebas del Sprint 1 (unitarias e integración)", "16/11/2026", "20/11/2026", "QA / Desarrollador"),
        (5, "Sprint Review y Retrospectiva 1", "20/11/2026", "20/11/2026", "Todo el equipo Scrum"),
        (6, "Sprint 2: ejemplares, préstamos y devoluciones (HU-07 a HU-11)", "23/11/2026", "04/12/2026", "Equipo de desarrollo"),
        (7, "Automatización E2E e integración continua", "30/11/2026", "04/12/2026", "QA"),
        (8, "Sprint Review y Retrospectiva 2 (Release 1.0)", "04/12/2026", "04/12/2026", "Todo el equipo Scrum"),
        (9, "Pruebas de regresión y aceptación final", "07/12/2026", "08/12/2026", "QA / Product Owner"),
        (10, "Documentación, evidencias y video demostrativo", "07/12/2026", "10/12/2026", "Scrum Master"),
        (11, "Entrega del proyecto", "11/12/2026", "11/12/2026", "Estudiante"),
    ], [0.8, 7.0, 2.3, 2.3, 3.6])

    E.append(Paragraph("2.6 Definición del primer release", H2))
    E.append(p("El <b>Release 1.0</b> entrega un producto mínimo viable con el que una biblioteca escolar puede "
               "trabajar desde el primer día: el personal se registra e inicia sesión, carga su catálogo, agrega "
               "ejemplares, presta libros con fecha de devolución, ve los préstamos activos y vencidos, registra "
               "devoluciones, recibe avisos de libros con pocos ejemplares y exporta el catálogo a Excel."))
    E.append(p("<b>Requerimientos funcionales:</b>"))
    E += tabla(["ID", "Requerimiento", "Historia"], RF, [2, 11, 3])
    E.append(p("<b>Requerimientos no funcionales:</b>"))
    E += tabla(["ID", "Tipo", "Descripción", "Historias"], RNF, [1.8, 2.6, 9, 2.6])

    # ---------------- 3. Scrum ----------------
    E.append(PageBreak())
    E.append(Paragraph("3. Metodología Scrum", H1))
    E.append(Paragraph("3.1 Tareas a ejecutar", H2))
    E.append(p("Cada historia de usuario se dividió en tareas técnicas estimadas en horas ideales:"))
    E += tabla(["ID", "Tarea", "Historia", "Horas", "Sprint"], TAREAS, [1.4, 8.6, 2.8, 1.4, 1.8])
    E.append(p(f"Total estimado: <b>{sum(t[3] for t in TAREAS)} horas</b>."))

    E.append(Paragraph("3.2 Equipo de trabajo", H2))
    E.append(p("Se define el equipo Scrum recomendado para el proyecto. Al tratarse de un trabajo académico "
               "individual, el estudiante asumió todos los roles, respetando las responsabilidades de cada uno."))
    E += tabla(["Rol", "Habilidades requeridas", "Responsabilidades"], [
        ("Product Owner", "Conocimiento de la gestión de bibliotecas, comunicación, priorización.",
         "Define la visión, redacta y prioriza el Product Backlog, acepta o rechaza historias en la Sprint Review."),
        ("Scrum Master", "Dominio de Scrum, facilitación, resolución de impedimentos.",
         "Facilita las ceremonias, elimina impedimentos, vela por el uso de Jira y por la mejora continua."),
        ("Desarrollador backend", "Python, Flask, SQL, seguridad web.",
         "Implementa rutas, modelo de datos y reglas de negocio; escribe pruebas unitarias."),
        ("Desarrollador frontend", "HTML, CSS, Jinja2, usabilidad.",
         "Construye las pantallas, mensajes y navegación del sistema."),
        ("QA / Tester", "Diseño de casos de prueba, pytest, Playwright, CI.",
         "Elabora el plan de pruebas, automatiza pruebas, reporta defectos y valida criterios de aceptación."),
    ], [3.2, 5.4, 7.4])

    E.append(Paragraph("3.3 Herramientas de trabajo", H2))
    E += tabla(["Herramienta", "Propósito"], [
        ("Jira Software (plantilla Scrum)", "Product Backlog, épicas, historias con puntos y criterios de aceptación, sprints y tablero."),
        ("GitHub", "Repositorio del código fuente y de las pruebas automatizadas."),
        ("GitHub Actions", "Integración continua: ejecuta las pruebas automáticamente en cada push."),
        ("Visual Studio Code", "Entorno de desarrollo."),
        ("Microsoft Teams", "Daily Scrum y reuniones del equipo."),
        ("OneDrive institucional", "Almacenamiento del documento y del video de entrega."),
    ], [5, 11])

    E.append(Paragraph("3.4 Épicas", H2))
    E += tabla(["ID", "Épica", "Descripción", "Historias"], EPICAS, [1.6, 4, 6.4, 4])

    E.append(Paragraph("3.5 Ceremonias de Scrum", H2))
    E.append(p("Sprints de dos semanas. La Daily Scrum se realiza de lunes a viernes a las 8:30 a. m. (15 minutos) "
               "respondiendo: qué hice ayer, qué haré hoy y qué me impide avanzar."))
    E += tabla(["Ceremonia", "Sprint", "Fecha", "Hora", "Duración"], [
        ("Sprint Planning", "Sprint 1", "Lunes 09/11/2026", "9:00 a. m.", "2 h"),
        ("Daily Scrum", "Sprint 1", "10/11/2026 al 20/11/2026 (L-V)", "8:30 a. m.", "15 min"),
        ("Backlog Refinement", "Sprint 1", "Miércoles 18/11/2026", "3:00 p. m.", "1 h"),
        ("Sprint Review", "Sprint 1", "Viernes 20/11/2026", "2:00 p. m.", "1 h"),
        ("Sprint Retrospective", "Sprint 1", "Viernes 20/11/2026", "3:15 p. m.", "45 min"),
        ("Sprint Planning", "Sprint 2", "Lunes 23/11/2026", "9:00 a. m.", "2 h"),
        ("Daily Scrum", "Sprint 2", "24/11/2026 al 04/12/2026 (L-V)", "8:30 a. m.", "15 min"),
        ("Backlog Refinement", "Sprint 2", "Miércoles 02/12/2026", "3:00 p. m.", "1 h"),
        ("Sprint Review (Release 1.0)", "Sprint 2", "Viernes 04/12/2026", "2:00 p. m.", "1 h"),
        ("Sprint Retrospective", "Sprint 2", "Viernes 04/12/2026", "3:15 p. m.", "45 min"),
    ], [4.2, 1.8, 5.2, 2.4, 2.4])

    E.append(Paragraph("3.6 Historias de usuario", H2))
    E.append(p("Los puntos de historia se estimaron con Planning Poker usando la serie de Fibonacci (1, 2, 3, 5, 8). "
               "Las historias están registradas en Jira con sus criterios de aceptación y puntos."))
    E += tabla(["ID", "Historia", "Épica", "Puntos", "Prioridad", "Sprint"],
               [(h[0], h[1], h[2], h[7], h[8], h[9]) for h in HISTORIAS], [1.6, 6.4, 1.8, 1.6, 2.2, 1.6])
    s1 = sum(h[7] for h in HISTORIAS if h[9] == 1)
    s2 = sum(h[7] for h in HISTORIAS if h[9] == 2)
    E.append(p(f"Total: <b>{s1 + s2} puntos</b> (Sprint 1: {s1} puntos; Sprint 2: {s2} puntos)."))
    for h in HISTORIAS:
        bloque = [Paragraph(f"<b>{h[0]} — {h[1]}</b> ({h[7]} puntos · {h[2]} · Prioridad {h[8]} · Sprint {h[9]})", CUERPO),
                  p(f"<i>Como {h[3]}, quiero {h[4]} para {h[5]}.</i>"),
                  Paragraph("Criterios de aceptación:", CUERPO)]
        bloque += vinetas(h[6])
        E += [KeepTogether(bloque), Spacer(1, 4)]

    # ---------------- 4. Plan de pruebas ----------------
    E.append(PageBreak())
    E.append(Paragraph("4. Plan de pruebas", H1))
    E.append(Paragraph("4.1 Requerimientos funcionales y no funcionales relacionados con las historias", H2))
    E.append(p("La matriz de trazabilidad relaciona cada requerimiento con su historia y con las pruebas que lo verifican "
               "(archivos de la carpeta <i>tests</i> del repositorio):"))
    pruebas_por_hu = {
        "HU-01": "test_hu01_* (3), E2E", "HU-02": "test_hu02_* (4), E2E", "HU-03": "test_unit (4), test_hu03_* (3), E2E",
        "HU-04": "test_hu04_editar_libro", "HU-05": "test_hu05_* (2)", "HU-06": "test_hu06_buscar_por_autor, E2E",
        "HU-07": "test_hu07_* (2), E2E", "HU-08": "test_unit (3), test_hu08_* (3), E2E", "HU-09": "test_unit, test_hu09_* (2), E2E",
        "HU-10": "test_unit, test_hu10_* (3), E2E", "HU-11": "test_hu11_exportar_csv"}
    E += tabla(["Req.", "Historia", "Pruebas automatizadas", "Tipo"],
               [(r[0], r[2], pruebas_por_hu[r[2]], "Funcional") for r in RF] +
               [("RNF-01", "HU-01, HU-02", "test_hu01_*, test_hu02_rutas_protegidas", "Seguridad"),
                ("RNF-02", "HU-06, HU-10", "Prueba manual de tiempo de respuesta", "Rendimiento"),
                ("RNF-03", "Todas", "Prueba exploratoria manual", "Usabilidad"),
                ("RNF-04", "Todas", "E2E en Edge (Windows) y Chromium (Linux, CI)", "Portabilidad"),
                ("RNF-05", "HU-05, HU-08, HU-10", "test_hu05_no_elimina..., test_hu08_prestamo_sin_ejemplares, test_hu10_no_devuelve_dos_veces", "Integridad"),
                ("RNF-07", "Todas", "GitHub Actions ejecuta toda la suite", "Calidad")],
               [1.8, 2.6, 8.6, 3])

    E.append(Paragraph("4.2 Criterios de aceptación y rechazo de pruebas", H2))
    E.append(p("<b>Un caso de prueba se acepta (Aprobado)</b> cuando el resultado obtenido coincide exactamente con el "
               "resultado esperado y no se produce ningún error no controlado. <b>Se rechaza (Fallido)</b> cuando el "
               "resultado difiere, la aplicación muestra un error del servidor (HTTP 500) o los datos quedan "
               "inconsistentes (por ejemplo, ejemplares negativos)."))
    E.append(p("<b>Criterios para aceptar una historia (Definition of Done):</b>"))
    E += vinetas(["Todos sus criterios de aceptación se cumplen y fueron verificados.",
                  "Sus pruebas automatizadas pasan al 100 % en local y en GitHub Actions.",
                  "No tiene defectos abiertos de severidad Crítica ni Alta.",
                  "El código está en el repositorio y el Product Owner la aprobó en la Sprint Review."])
    E.append(p("<b>Criterios para rechazar el release:</b> cualquier prueba automatizada fallida, un defecto Crítico o Alto "
               "abierto, o menos del 95 % de los casos manuales aprobados. <b>Criterios de suspensión:</b> se detienen "
               "las pruebas si la aplicación no inicia o si el entorno de pruebas no está disponible; se reanudan al corregirse."))
    E += tabla(["Severidad", "Definición", "¿Bloquea la entrega?"], [
        ("Crítica", "El sistema cae o se pierden/corrompen datos (ej. ejemplares negativos).", "Sí"),
        ("Alta", "Una funcionalidad principal no funciona y no hay alternativa.", "Sí"),
        ("Media", "La funcionalidad falla parcialmente o existe una alternativa.", "No, se planifica"),
        ("Baja", "Detalle visual, de texto u ortografía.", "No"),
    ], [2.6, 9.6, 3.8])

    E.append(Paragraph("4.3 Herramientas de pruebas", H2))
    E += tabla(["Herramienta", "Uso", "Justificación"], [
        ("pytest", "Pruebas unitarias y de integración.",
         "Estándar de facto en Python, sintaxis simple con assert, fixtures para preparar datos y base de datos temporal por prueba."),
        ("Flask test client", "Peticiones HTTP sin levantar servidor.",
         "Incluido en Flask; permite probar rutas, sesiones y redirecciones de forma rápida."),
        ("Playwright (pytest-playwright)", "Pruebas E2E en navegador real.",
         "Esperas automáticas (menos pruebas inestables que Selenium), soporta Edge, Chrome y Firefox, modo visible para la demostración."),
        ("pytest-html", "Reporte HTML de resultados.", "Genera evidencia legible y archivable de cada ejecución."),
        ("GitHub Actions", "Integración continua.", "Gratuito para repositorios públicos; ejecuta toda la suite en cada push y guarda el reporte."),
        ("Jira", "Registro de defectos.", "Mismo lugar que las historias, lo que mantiene la trazabilidad."),
    ], [3.6, 4, 8.4])

    E.append(Paragraph("4.4 Cronograma de ejecución de pruebas", H2))
    E += tabla(["Actividad de prueba", "Tipo", "Fecha", "Responsable"], [
        ("Diseño de casos de prueba del Sprint 1", "Manual", "09/11 – 11/11/2026", "QA"),
        ("Pruebas unitarias de reglas de negocio", "Automatizada", "Continuo, 10/11 – 20/11/2026", "Desarrollador"),
        ("Pruebas de integración HU-01 a HU-06", "Automatizada", "16/11 – 19/11/2026", "QA"),
        ("Pruebas exploratorias Sprint 1", "Manual", "19/11/2026", "QA / Product Owner"),
        ("Diseño de casos de prueba del Sprint 2", "Manual", "23/11 – 25/11/2026", "QA"),
        ("Pruebas de integración HU-07 a HU-11", "Automatizada", "30/11 – 03/12/2026", "QA"),
        ("Prueba E2E del flujo completo (Playwright)", "Automatizada", "01/12 – 03/12/2026", "QA"),
        ("Configuración de CI en GitHub Actions", "Automatizada", "03/12/2026", "QA / Scrum Master"),
        ("Pruebas de usabilidad y rendimiento", "Manual", "07/12/2026", "QA"),
        ("Regresión completa y aceptación (UAT)", "Automatizada + Manual", "08/12/2026", "QA / Product Owner"),
    ], [7, 3.2, 3.6, 2.2 + 0.2])

    E.append(Paragraph("4.5 Plantillas para casos de prueba", H2))
    E.append(p("<b>Plantilla de caso de prueba</b> (basada en ISO/IEC/IEEE 29119-3):"))
    E += tabla(["Campo", "Descripción"], [
        ("ID del caso", "CP-XX"), ("Historia / Requerimiento", "HU-XX / RF-XX"), ("Título", "Qué se prueba"),
        ("Precondiciones", "Estado necesario antes de ejecutar"), ("Datos de prueba", "Valores de entrada"),
        ("Pasos", "Acciones numeradas"), ("Resultado esperado", "Lo que debe ocurrir"),
        ("Resultado obtenido", "Lo que ocurrió"), ("Estado", "Aprobado / Fallido / Bloqueado"),
        ("Tipo", "Manual / Automatizada (nombre de la prueba)"), ("Ejecutado por / Fecha", "Responsable y fecha"),
    ], [5, 11])
    E.append(p("<b>Casos de prueba documentados (ejemplos):</b>"))
    E += tabla(["ID", "HU", "Pasos y datos", "Resultado esperado", "Obtenido / Estado"], [
        ("CP-01", "HU-02", "1. Abrir /login. 2. Usuario “ana”, clave “malaclave”. 3. Entrar.",
         "Mensaje “Usuario o contraseña incorrectos”; no accede.", "Igual al esperado / Aprobado (test_hu02_login_incorrecto)"),
        ("CP-02", "HU-03", "Registrar libro sin autor y con ejemplares −2.",
         "Mensajes “El autor es obligatorio” y “Los ejemplares no pueden ser negativos”; no se guarda.",
         "Igual al esperado / Aprobado (test_hu03_datos_invalidos)"),
        ("CP-03", "HU-08", "Libro con 3 ejemplares; prestar a “Ana Pérez” por 7 días.",
         "“Préstamo registrado” con fecha de devolución; quedan 2 ejemplares.",
         "Igual al esperado / Aprobado (test_hu08_prestamo_descuenta_ejemplar)"),
        ("CP-04", "HU-08", "Libro con 0 ejemplares; intentar prestarlo.", "“No hay ejemplares disponibles”; sigue en 0.",
         "Igual al esperado / Aprobado (test_hu08_prestamo_sin_ejemplares)"),
        ("CP-05", "HU-09", "Libro con 1 ejemplar y mínimo 1; abrir catálogo.", "Aviso “Pocos ejemplares… (1)” y fila resaltada.",
         "Igual al esperado / Aprobado (test_hu09_alerta_pocos_ejemplares)"),
        ("CP-06", "HU-10", "Dos préstamos activos, uno con fecha de devolución pasada; abrir préstamos activos.",
         "Activos: 2 · Vencidos: 1.", "Igual al esperado / Aprobado (test_hu10_listado_y_vencidos)"),
        ("CP-07", "RNF-03", "Usuario nuevo registra un libro y un préstamo sin ayuda.", "Lo logra en menos de 3 minutos.",
         "Manual / Aprobado"),
    ], [1.3, 1.5, 4.6, 4.3, 4.3])
    E.append(p("<b>Plantilla de reporte de defectos:</b>"))
    E += tabla(["Campo", "Descripción"], [
        ("ID del defecto", "BUG-XX"), ("Caso de prueba / Historia", "CP-XX / HU-XX"), ("Resumen", "Descripción breve"),
        ("Pasos para reproducir", "Acciones exactas"), ("Resultado esperado vs. obtenido", "Diferencia observada"),
        ("Severidad y prioridad", "Crítica / Alta / Media / Baja"), ("Evidencia", "Captura o reporte de pytest"),
        ("Estado", "Abierto / En progreso / Resuelto / Cerrado"), ("Asignado a / Fecha", "Responsable y fecha"),
    ], [5, 11])
    E.append(p("<b>Plantilla de resumen de ejecución:</b> fecha, versión probada, total de casos, aprobados, fallidos, "
               "bloqueados, porcentaje de aprobación, defectos abiertos por severidad y decisión (aceptar / rechazar release)."))

    E.append(Paragraph("4.6 Equipos de pruebas y responsabilidades", H2))
    E += tabla(["Rol", "Pruebas que ejecuta", "Responsabilidades"], [
        ("Desarrollador", "Unitarias (tests/test_unit.py).", "Escribir y mantener las pruebas de reglas de negocio junto con el código."),
        ("QA / Tester", "Integración (tests/test_app.py), E2E (tests/test_e2e.py), exploratorias, rendimiento.",
         "Diseñar casos, automatizar, mantener la CI, registrar defectos en Jira y emitir el resumen de ejecución."),
        ("Product Owner", "Pruebas de aceptación (UAT).", "Validar los criterios de aceptación y aprobar las historias en la Sprint Review."),
        ("Scrum Master", "Verificación del proceso.", "Asegurar que se cumpla la Definition of Done y que los defectos se atiendan."),
    ], [3, 5.5, 7.5])

    E.append(Paragraph("4.7 Plan de automatización de pruebas", H2))
    E.append(p("<b>Estrategia:</b> se sigue la pirámide de pruebas: muchas pruebas unitarias rápidas en la base, pruebas de "
               "integración por cada historia en el medio y una prueba E2E que recorre el flujo completo en la cima. "
               "Cada prueba crea su propia base de datos SQLite temporal, por lo que son independientes y repetibles."))
    E += tabla(["Nivel", "Archivo", "Cantidad", "Qué verifica"], [
        ("Unitarias", "tests/test_unit.py", "9", "Validación de libros, cálculo de préstamo, pocos ejemplares y vencimiento."),
        ("Integración", "tests/test_app.py", "25", "Cada historia HU-01 a HU-11: rutas, sesiones, base de datos y mensajes."),
        ("E2E (Playwright)", "tests/test_e2e.py", "1 flujo", "Registro, login, libros, alerta, ejemplares, búsqueda, préstamo, devolución y logout en el navegador."),
    ], [3, 3.6, 2, 7.4])
    E.append(p("<b>Ejecución:</b> en local con <i>python -m pytest -v</i>; la prueba E2E puede verse en pantalla con "
               "<i>python -m pytest tests/test_e2e.py --headed --slowmo 600</i>. En GitHub Actions el flujo "
               "<i>.github/workflows/pruebas.yml</i> instala las dependencias, ejecuta toda la suite en cada push y "
               "publica el reporte HTML como artefacto. La prueba E2E guarda además una captura de cada paso en <i>docs/evidencias/e2e</i>. Una historia no se considera terminada si su prueba falla."))

    E.append(Paragraph("4.8 Ejecución y demostración", H2))
    E.append(p("Resultado de la ejecución de la suite completa: <b>35 pruebas aprobadas, 0 fallidas</b>."))
    E += imagen("06-pruebas-consola.png", "Figura 1. Ejecución de las pruebas automatizadas con pytest.", 14)
    E += imagen("07-reporte-html.png", "Figura 2. Reporte HTML generado por pytest-html.")

    # ---------------- 5. Demostración ----------------
    E.append(Paragraph("5. Demostración y entregables", H1))
    E.append(p("A continuación se muestra el incremento del sistema correspondiente al primer release. El video "
               "demostrativo recorre estas funcionalidades y la ejecución de las pruebas automatizadas."))
    E += imagen("01-login.png", "Figura 3. Inicio de sesión (HU-02).", 13)
    E += imagen("02-catalogo.png", "Figura 4. Catálogo con búsqueda, alerta de pocos ejemplares y acciones (HU-03 a HU-07, HU-09, HU-11).", 14)
    E += imagen("03-nuevo-libro.png", "Figura 5. Registro de libro (HU-03).", 13)
    E += imagen("04-prestamo.png", "Figura 6. Registro de préstamo con fecha de devolución (HU-08).", 13)
    E += imagen("05-prestamos-activos.png", "Figura 7. Préstamos activos y devolución (HU-10).", 13)
    E.append(p("<b>Entregables:</b> este documento en PDF; el video demostrativo; el repositorio de código en GitHub "
               "(incluye las pruebas automatizadas en la carpeta <i>tests</i> y la integración continua); y el proyecto "
               "en Jira con las épicas e historias de usuario. Conforme a las instrucciones de entrega, los enlaces "
               "funcionales se suministran en el campo “Texto en línea” de la plataforma y no dentro de este PDF."))

    # ---------------- 6. Conclusiones ----------------
    E.append(Paragraph("6. Conclusiones", H1))
    E.append(p("El desarrollo de BiblioGestor demostró que Scrum permite entregar valor de forma incremental aun en un "
               "proyecto pequeño: dividir el trabajo en épicas, historias y tareas estimadas facilitó planificar dos "
               "sprints realistas y entregar al final un release funcional que resuelve un problema concreto de las "
               "bibliotecas escolares: saber qué libros hay, quién los tiene y cuándo deben regresar."))
    E.append(p("Escribir criterios de aceptación claros desde el inicio fue clave para el plan de pruebas, porque cada "
               "criterio se convirtió directamente en una prueba automatizada. La combinación de pytest, Playwright y "
               "GitHub Actions dio confianza para modificar el código sin romper funcionalidades existentes: las 35 "
               "pruebas se ejecutan en segundos y en cada cambio."))
    E.append(p("Como trabajo futuro se proponen el registro de lectores con carné, reservas en línea, multas por "
               "atraso y notificaciones por correo, que pueden incorporarse en próximos sprints a partir de la base "
               "construida."))

    # ---------------- 7. Bibliografía ----------------
    E.append(Paragraph("7. Bibliografía", H1))
    refs = [
        "Schwaber, K. y Sutherland, J. (2020). <i>La Guía de Scrum: la guía definitiva de Scrum, las reglas del juego</i>. Scrum.org.",
        "Cohn, M. (2004). <i>User Stories Applied: For Agile Software Development</i>. Addison-Wesley.",
        "Sommerville, I. (2011). <i>Ingeniería de software</i> (9.ª ed.). Pearson Educación.",
        "International Software Testing Qualifications Board (2023). <i>ISTQB Certified Tester Foundation Level Syllabus v4.0</i>. ISTQB.",
        "ISO/IEC/IEEE (2021). <i>ISO/IEC/IEEE 29119-3:2021 Software and systems engineering — Software testing — Part 3: Test documentation</i>. ISO.",
        "Pallets Projects (2025). <i>Flask Documentation (3.1.x)</i>. Documentación oficial de Flask.",
        "pytest-dev (2025). <i>pytest Documentation</i>. Documentación oficial de pytest.",
        "Microsoft (2025). <i>Playwright for Python Documentation</i>. Documentación oficial de Playwright.",
        "GitHub (2025). <i>GitHub Actions Documentation</i>. Documentación oficial de GitHub.",
        "Atlassian (2025). <i>Jira Software: guía de Scrum y backlog</i>. Documentación oficial de Atlassian.",
    ]
    E += [Paragraph(r, ParagraphStyle("ref", parent=CUERPO, leftIndent=18, firstLineIndent=-18)) for r in refs]

    doc.multiBuild(E)
    return salida


def exportar_jira():
    """CSV para importar en Jira (Configuración > Sistema > Importación externa > CSV)."""
    ruta = DOCS / "jira_historias.csv"
    with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Issue ID", "Parent ID", "Issue Type", "Summary", "Description", "Story Points", "Priority", "Labels"])
        prioridad = {"Alta": "High", "Media": "Medium", "Baja": "Low"}
        for i, (eid, nombre, desc, _) in enumerate(EPICAS, start=1):
            w.writerow([i, "", "Epic", f"{eid} {nombre}", desc, "", "Medium", "release-1"])
        mapa = {e[0]: i for i, e in enumerate(EPICAS, start=1)}
        for j, h in enumerate(HISTORIAS, start=100):
            criterios = "\n".join(f"* {c}" for c in h[6])
            desc = f"Como {h[3]}, quiero {h[4]} para {h[5]}.\n\nCriterios de aceptación:\n{criterios}"
            w.writerow([j, mapa[h[2]], "Story", f"{h[0]} {h[1]}", desc, h[7], prioridad[h[8]], f"sprint-{h[9]}"])
    return ruta


if __name__ == "__main__":
    print("PDF:", construir())
    print("CSV Jira:", exportar_jira())
    if "[" in NOMBRE or "[" in MATRICULA:
        print("AVISO: complete NOMBRE y MATRICULA al inicio de este archivo y vuelva a generar.")
