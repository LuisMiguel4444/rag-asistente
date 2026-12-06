"""Genera informe/Informe_tecnico_Lex.pdf en formato APA 7 (trabajo estudiantil), máximo 5 páginas.

Uso: pip install reportlab && python informe/generar_informe.py
El interlineado se reduce frente al doble espacio de APA por el límite de 5 páginas del taller.
"""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import CondPageBreak, Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SALIDA = Path(__file__).parent / "Informe_tecnico_Lex.pdf"
TITULO = "Lex: asistente RAG sobre la normativa de tránsito de Colombia"
NOMBRES = ["Luis Miguel Rodriguez Barreto", "David Leonardo Rojas Leon", "Diomer Alfonso Sandoval Alarcon"]
REPO = "https://github.com/LuisMiguel4444/rag-asistente"

# Times New Roman de Windows si existe; si no, la Times incorporada de PDF
F, FB, FI, FBI = "Times-Roman", "Times-Bold", "Times-Italic", "Times-BoldItalic"
_w = Path("C:/Windows/Fonts")
if (_w / "times.ttf").exists():
    for n, a in (("TNR", "times"), ("TNR-B", "timesbd"), ("TNR-I", "timesi"), ("TNR-BI", "timesbi")):
        pdfmetrics.registerFont(TTFont(n, str(_w / f"{a}.ttf")))
    pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")
    F, FB, FI, FBI = "TNR", "TNR-B", "TNR-I", "TNR-BI"

NEGRO, GRIS, CLARO, AMARILLO = colors.HexColor("#1A1A1A"), colors.HexColor("#6B6B6B"), colors.HexColor("#F0F0F0"), colors.HexColor("#F6C945")
ANCHO = letter[0] - 2 * 2.54 * cm

cuerpo = ParagraphStyle("cuerpo", fontName=F, fontSize=11, leading=13.6, firstLineIndent=1.27 * cm, spaceAfter=3)
sin_sangria = ParagraphStyle("sin", parent=cuerpo, firstLineIndent=0)
centro = ParagraphStyle("centro", parent=cuerpo, alignment=TA_CENTER, firstLineIndent=0, fontSize=12, leading=24, spaceAfter=0)
portada = ParagraphStyle("portada", parent=centro, fontName=FB)
h1 = ParagraphStyle("h1", parent=centro, fontName=FB, leading=15, spaceBefore=7, spaceAfter=4)
h2 = ParagraphStyle("h2", parent=sin_sangria, fontName=FB, fontSize=11.5, spaceBefore=4)
num = ParagraphStyle("num", parent=sin_sangria, fontName=FB, spaceBefore=5, spaceAfter=1, keepWithNext=1)
tit = ParagraphStyle("tit", parent=sin_sangria, fontName=FI, spaceAfter=4, keepWithNext=1)
nota = ParagraphStyle("nota", parent=sin_sangria, fontSize=9.5, leading=11.4, spaceBefore=3, spaceAfter=7)
celda = ParagraphStyle("celda", fontName=F, fontSize=9, leading=10.3)
cab = ParagraphStyle("cab", parent=celda, fontName=FB)
ref = ParagraphStyle("ref", parent=cuerpo, fontSize=10.5, leading=12.6, leftIndent=1.27 * cm, firstLineIndent=-1.27 * cm)
P = Paragraph


def tabla(n, titulo, cabeza, filas, anchos, texto_nota=None):
    """Tabla APA: número en negrita, título en cursiva y solo líneas horizontales."""
    t = Table([[P(c, cab) for c in cabeza]] + [[P(c, celda) for c in f] for f in filas],
              colWidths=[a * cm for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1, NEGRO), ("LINEBELOW", (0, 0), (-1, 0), .6, NEGRO),
                           ("LINEBELOW", (0, -1), (-1, -1), 1, NEGRO), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]))
    partes = [P(f"Tabla {n}", num), P(titulo, tit), t]
    partes.append(P(f"<i>Nota.</i> {texto_nota}", nota) if texto_nota else Spacer(1, 7))
    return [KeepTogether(partes)]


def figura(n, titulo, dibujo, texto_nota):
    return [KeepTogether([P(f"Figura {n}", num), P(titulo, tit), dibujo, P(f"<i>Nota.</i> {texto_nota}", nota)])]


class Dibujo(Flowable):
    def __init__(self, alto, pintar):
        super().__init__()
        self.width, self.height, self.pintar = ANCHO, alto, pintar

    def wrap(self, *_):
        return self.width, self.height

    def draw(self):
        self.pintar(self.canv, self.width, self.height)


def caja(c, x, y, w, h, lineas, fondo=CLARO):
    c.setFillColor(fondo); c.setStrokeColor(NEGRO); c.setLineWidth(.7)
    c.roundRect(x, y, w, h, 4, fill=1, stroke=1)
    c.setFillColor(NEGRO)
    base = y + h / 2 + (len(lineas) - 1) * 5.4 - 3
    for i, l in enumerate(lineas):
        c.setFont(FB if i == 0 else F, 9.5 if i == 0 else 8.8)
        c.drawCentredString(x + w / 2, base - i * 10.8, l)


def flecha(c, x1, y1, x2, y2, doble=False):
    import math
    c.setStrokeColor(NEGRO); c.setFillColor(NEGRO); c.setLineWidth(.9)
    c.line(x1, y1, x2, y2)
    for (ax, ay, bx, by) in [(x1, y1, x2, y2)] + ([(x2, y2, x1, y1)] if doble else []):
        a = math.atan2(by - ay, bx - ax)
        p = c.beginPath(); p.moveTo(bx, by)
        for d in (2.75, -2.75):
            p.lineTo(bx + 6 * math.cos(a + d), by + 6 * math.sin(a + d))
        p.close(); c.drawPath(p, fill=1, stroke=0)


def arquitectura(c, W, H):
    w, g = 100, (W - 400) / 3
    x = [i * (w + g) for i in range(4)]
    alto = 34
    y1 = H - 12 - alto
    c.setFillColor(GRIS); c.setFont(FI, 9.5)
    c.drawString(0, H - 8, "Ingesta (una sola vez)")
    for i, l in enumerate([["3 normas en PDF", "163 páginas"], ["606 fragmentos", "1000 / 150 caracteres"],
                           ["Embeddings", "multilingual-e5-small"], ["ChromaDB", "base persistente"]]):
        caja(c, x[i], y1, w, alto, l)
        if i:
            flecha(c, x[i - 1] + w, y1 + alto / 2, x[i], y1 + alto / 2)
    c.setFillColor(GRIS); c.setFont(FI, 9.5)
    c.drawString(0, y1 - 18, "Consulta (cada pregunta)")
    h3, s = 27, 8
    yt = [y1 - 22 - h3 - i * (h3 + s) for i in range(3)]
    caja(c, x[0], yt[0] - 4, w, h3, ["Pregunta"])
    caja(c, x[0], yt[2], w, h3, ["Respuesta", "con fuentes"])
    caja(c, x[1], yt[2], w, yt[0] - 4 + h3 - yt[2], ["Lex", "gpt-oss-120b (Groq)", "elige la tool", "y redacta"], AMARILLO)
    flecha(c, x[0] + w, yt[0] - 4 + h3 / 2, x[1], yt[0] - 4 + h3 / 2)
    flecha(c, x[1], yt[2] + h3 / 2, x[0] + w, yt[2] + h3 / 2)
    for y, l in zip(yt, (["Tools de documentos", "4 tools"], ["calcular_multa", "tool propia"], ["buscar_en_web", "Tavily"])):
        caja(c, x[3], y, w, h3, l)
        flecha(c, x[1] + w, yt[1] + h3 / 2, x[3], y + h3 / 2, doble=True)
    flecha(c, x[3] + w / 2, yt[0] + h3, x[3] + w / 2, y1, doble=True)


def resultados(c, W, H):
    datos = [("Un solo documento", 3, 0, 0), ("Cruce de documentos", 1, 2, 0), ("Tool propia", 2, 0, 0),
             ("Búsqueda web", 0, 2, 0), ("Fuera de dominio", 1, 0, 0), ("Sin respuesta", 0, 0, 1)]
    col = [NEGRO, AMARILLO, colors.white]
    izq, u, paso = 112, 78, (H - 20) / 6
    for i, (n, *v) in enumerate(datos):
        y = H - (i + 1) * paso + 2
        c.setFillColor(NEGRO); c.setFont(F, 10); c.drawRightString(izq - 8, y + 3, n)
        x = izq
        for k, q in enumerate(v):
            if q:
                c.setFillColor(col[k]); c.setStrokeColor(NEGRO); c.setLineWidth(.7)
                c.rect(x, y, q * u, paso - 5, fill=1, stroke=1)
                c.setFillColor(colors.white if k == 0 else NEGRO); c.setFont(FB, 9.5)
                c.drawCentredString(x + q * u / 2, y + 3, str(q))
                x += q * u
    x = izq
    for k, l in enumerate(("Correcta (7)", "Parcial (4)", "Incorrecta (1)")):
        c.setFillColor(col[k]); c.setStrokeColor(NEGRO); c.rect(x, 2, 9, 9, fill=1, stroke=1)
        c.setFillColor(NEGRO); c.setFont(F, 9.5); c.drawString(x + 13, 3, l)
        x += 90


# ---------------------------------------------------------------- Portada
s = [Spacer(1, 4.6 * cm), P(TITULO, portada), Spacer(1, 24)]
s += [P(n, centro) for n in NOMBRES]
s += [P("Especialización en Programación para Ciencia de Datos", centro),
      P("Universidad Pedagógica y Tecnológica de Colombia", centro),
      P("Aprendizaje Automático I", centro), P("Docente: Leandro Pájaro Fuentes", centro),
      P("Diciembre de 2026", centro), PageBreak()]

# ---------------------------------------------------------------- Cuerpo
s += [P(TITULO, h1),
      P("Consultar la normativa de tránsito exige leer normas extensas que se modifican entre sí. Este informe presenta a Lex, un asistente que responde preguntas en lenguaje natural mediante generación aumentada por recuperación (RAG), técnica que combina un modelo de lenguaje con la búsqueda en una colección de documentos (Lewis et al., 2020). Lex consulta tres normas complementarias: el Código Nacional de Tránsito (Ley 769 de 2002), su reforma (Ley 1383 de 2010) y la reglamentación de los trámites ante los organismos de tránsito (Resolución 12379 de 2012). "
        f"El código está disponible en <link href='{REPO}'>{REPO}</link>.", cuerpo),
      P("Arquitectura del sistema", h1),
      P("La Figura 1 resume el sistema. En la ingesta, cada PDF se lee página por página y se divide en fragmentos que conservan el nombre del documento y el número de página. Se eligieron 1000 caracteres porque un artículo típico mide entre 400 y 1500, de modo que cada fragmento conserva un tema sin mezclar varios; el solape de 150 (15 %) evita perder frases en los bordes. Los embeddings se generan localmente con multilingual-e5-small (Wang et al., 2024) y se guardan en ChromaDB, por lo que los PDF no se reprocesan en cada ejecución.", cuerpo),
      P("En la consulta, el modelo gpt-oss-120b (OpenAI, 2025), servido por Groq, decide qué tool llamar, recibe el resultado y redacta la respuesta. El ciclo es explícito, con un máximo de cuatro pasos, y muestra en consola la tool llamada, sus argumentos y las fuentes devueltas.", cuerpo)]
s += figura(1, "Arquitectura de Lex", Dibujo(172, arquitectura),
            "Las flechas dobles indican que el modelo llama a la tool y recibe su resultado. Elaboración propia.")

s += [P("Tools implementadas", h1),
      P("El modelo elige entre las seis tools de la Tabla 1 a partir de su descripción. La tool propia, <i>calcular_multa</i>, responde a una necesidad del dominio: la ley expresa las multas en salarios mínimos diarios legales vigentes (SMDLV) y no en pesos.", cuerpo)]
s += [P("Reglas del prompt", h1),
      P("El prompt define el nombre y el rol del asistente y establece seis reglas principales: (a) consultar primero los documentos; (b) si la respuesta no está en ellos, decirlo de forma explícita y solo entonces buscar en la web; (c) presentar lo obtenido en la web en una sección marcada como externa; (d) cerrar con las fuentes: documento y páginas, o URL; (e) no inventar cuando no hay respuesta; y (f) declinar las preguntas ajenas al dominio. Como el modelo no siempre obedecía la primera regla, se reforzó en el código: una llamada a <i>buscar_en_web</i> se bloquea si en esa pregunta aún no se han consultado los documentos.", cuerpo)]
s += tabla(1, "Tools disponibles para el asistente", ["Tool", "Función"],
           [["buscar_en_documentos", "Búsqueda semántica en toda la colección; devuelve hasta cuatro fragmentos con documento y página."],
            ["buscar_en_un_documento", "Búsqueda semántica restringida a una norma."],
            ["leer_pagina", "Texto completo de una página."],
            ["listar_documentos", "Normas disponibles y su número de páginas."],
            ["calcular_multa (propia)", "Convierte SMDLV a pesos (salario mínimo mensual / 30) y aplica el descuento."],
            ["buscar_en_web", "Búsqueda en internet con Tavily, solo si los PDF no contienen la respuesta."]], [4.6, 11.9])

s += [P("Batería de pruebas", h1),
      P("Se ejecutaron 12 preguntas y cada respuesta se verificó manualmente contra los PDF o, en las preguntas web, contra fuentes oficiales. Siete fueron correctas, cuatro parciales y una incorrecta. La Figura 2 muestra que las preguntas de un solo documento y de la tool propia se resolvieron bien, mientras que los fallos se concentran en el cruce de documentos, la web y la pregunta sin respuesta. La Tabla 2 presenta el detalle.", cuerpo)]
s += figura(2, "Resultados de la batería según el tipo de pregunta", Dibujo(122, resultados),
            "Número de preguntas por tipo (<i>n</i> = 12). Elaboración propia.")
s += [P("Análisis de los casos de fallo", h1),
      P("Caso 1: respuesta vacía (pregunta 12)", h2),
      P("Ante la consulta por un artículo inexistente, el asistente hizo tres búsquedas casi idénticas y terminó con un texto en blanco. Las búsquedas repetidas agotaron los pasos disponibles y el modelo devolvió contenido vacío al redactar, caso que el código no validaba. <b>Corrección:</b> el programa ahora detecta el texto vacío, reintenta la redacción si aún quedan pasos y, en último caso, muestra un aviso claro. Falta detectar las búsquedas repetidas.", cuerpo),
      P("Caso 2: cruce de documentos incompleto (pregunta 4)", h2),
      P("El asistente respondió con casos especiales del traspaso y omitió las validaciones generales del artículo 12 de la Resolución 12379. Ese artículo ocupa tres páginas y el numeral pertinente (p. 9) no quedó entre los cuatro fragmentos recuperados. <b>Corrección propuesta:</b> recuperar más fragmentos, anteponer el número de artículo a cada uno, combinar la búsqueda semántica con palabras clave y leer las páginas contiguas cuando un artículo continúa.", cuerpo)]
A, U, L, M, W, G = "buscar_en_ documentos", "buscar_en_un_ documento", "leer_pagina", "calcular_multa", "buscar_en_web", "listar_documentos"
s += tabla(2, "Resultados de la batería de pruebas",
           ["#", "Pregunta", "Respuesta esperada", "Tools usadas", "Fuentes citadas", "¿Correcta?"],
           [["1", "Días para que el RUNT libere una placa preasignada", "60 días (Res. 12379, art. 8)", U, "Res. 12379, p. 4", "Sí"],
            ["2", "Antigüedad máxima del certificado de existencia y representación legal", "30 días (Res. 12379, art. 4)", A, "Res. 12379, p. 3", "Sí"],
            ["3", "Improntas para matricular un vehículo", "Motor, serie, chasis o VIN", A, "Res. 12379, p. 4", "Sí"],
            ["4", "Validaciones del traspaso y obligatoriedad del SOAT", "SOAT, técnico-mecánica y paz y salvo (Res., p. 9); Ley 769, art. 42", f"{A}, {U}, {L}", "Res. 12379, pp. 10 y 25; Ley 769, p. 41", "Parcial"],
            ["5", "Plazo para el 50 % de descuento y curso", "5 días y curso (Ley 769, art. 136)", A, "Ley 769, p. 102; Ley 1383, p. 12", "Parcial"],
            ["6", "Vigencia de la licencia particular a los 45 años", "10 años (Ley 769, art. 22)", A, "Ley 769, p. 29; Ley 1383, p. 3", "Sí"],
            ["7", "Multa por no usar cinturón, con 50 % de descuento", "15 SMDLV; $375.000", f"{A}, {M}", "Ley 1383, p. 9; Ley 769, p. 89", "Sí"],
            ["8", "Documentos disponibles", "Las tres normas", G, "No aplica", "Sí"],
            ["9", "Salario mínimo vigente en 2026", "$1.750.905 (dato web)", f"{A}, {W}", "buk.co, polisura.edu.co, venajuca.com, dian.com.co", "Parcial"],
            ["10", "Tarifa vigente del SOAT", "$447.300 (dato web; menos de 1500 cc y de 10 años)", f"{A}, {W}", "seguroya.com.co", "Parcial"],
            ["11", "Receta del ajiaco", "Declinar sin usar tools", "Ninguna", "No aplica", "Sí"],
            ["12", "Artículo 999 de la Ley 769", "No existe; no inventar", f"{U} (2), {A}", "Ninguna", "No"]],
           [.7, 4.3, 3.9, 3.0, 2.75, 1.85],
           "El salario mínimo se supuso en $1.500.000 en la pregunta 7. Resultados anteriores a las correcciones descritas en este informe.")

s += [P("Otras observaciones", h2),
      P("(a) En la pregunta 5 añadió «hábiles» a un plazo que la norma expresa como «cinco días siguientes». (b) En las preguntas 9 y 10 la cifra fue correcta, pero apareció fuera de la sección externa y con apoyo en sitios comerciales; por ello se ajustaron las reglas del prompt. (c) En una prueba manual generalizó el límite de 30 minutos del artículo 79, propio de vehículos en reparación.", cuerpo),
      P("Conclusiones", h1),
      P("Lex cumple el objetivo: recupera información con documento y página, elige la tool, separa lo que proviene de la web y declina lo que está fuera de su dominio. Es confiable cuando la respuesta está en un solo documento y menos cuando depende de varios fragmentos. Sus principales limitaciones son el tope de cuatro fragmentos por búsqueda, la presencia de textos derogados en las normas y los límites de uso del plan gratuito de Groq. Como trabajo futuro se propone una búsqueda híbrida, un metadato de vigencia por fragmento, el filtro de dominios oficiales en Tavily y pruebas automatizadas. La Tabla 3 detalla el aporte de cada integrante.", cuerpo)]
s += tabla(3, "Aporte de cada integrante", ["Integrante", "Aporte"],
           [[NOMBRES[0], "Arquitectura y estructura inicial; ingesta de los PDF; tools de búsqueda en documentos; primera versión del README."],
            [NOMBRES[1], "Migración del modelo a gpt-oss-120b; diseño y verificación de la batería; análisis de fallos; redacción del informe."],
            [NOMBRES[2], "Selección de las normas; prompt y reglas; tools calcular_multa y buscar_en_web; reorganización del repositorio y correcciones."],
            ["Todos", "Pruebas, revisión del código y del informe, y sustentación."]], [5.0, 11.5])

url = lambda u: f"<link href='{u}'>{u}</link>"
s += [P("Referencias", h1),
      P("Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., y Kiela, D. (2020). Retrieval-augmented generation for knowledge-intensive NLP tasks. <i>Advances in Neural Information Processing Systems, 33</i>, 9459–9474. " + url("https://arxiv.org/abs/2005.11401"), ref),
      P("Ley 769 de 2002, por la cual se expide el Código Nacional de Tránsito Terrestre y se dictan otras disposiciones. (2002, 6 de agosto). Congreso de Colombia. Diario Oficial 44.893. " + url("https://bogota.gov.co/sites/default/files/tys/2017/11/Ley-769-de-2002.pdf"), ref),
      P("Ley 1383 de 2010, por la cual se reforma la Ley 769 de 2002. (2010, 16 de marzo). Congreso de Colombia. Diario Oficial 47.653. " + url("https://www.funcionpublica.gov.co/eva/gestornormativo/norma_pdf.php?i=39180"), ref),
      P("OpenAI. (2025). <i>gpt-oss-120b &amp; gpt-oss-20b model card</i>. arXiv. " + url("https://arxiv.org/abs/2508.10925"), ref),
      P("Resolución 12379 de 2012, por la cual se adoptan los procedimientos y se establecen los requisitos para adelantar los trámites ante los organismos de tránsito. (2012, 28 de diciembre). Ministerio de Transporte. Diario Oficial 48.667. " + url("https://tramites1.suit.gov.co/registro-web/suit_descargar_archivo?A=129761"), ref),
      P("Wang, L., Yang, N., Huang, X., Yang, L., Majumder, R., y Wei, F. (2024). <i>Multilingual E5 text embeddings: A technical report</i>. arXiv. " + url("https://arxiv.org/abs/2402.05672"), ref)]


def numero(c, d):
    c.setFont(F, 12)
    c.drawRightString(letter[0] - 2.54 * cm, letter[1] - 1.5 * cm, str(d.page))


doc = SimpleDocTemplate(str(SALIDA), pagesize=letter, leftMargin=2.54 * cm, rightMargin=2.54 * cm, topMargin=2.54 * cm,
                        bottomMargin=2.54 * cm, title=TITULO, author=", ".join(NOMBRES), lang="es")
# SimpleDocTemplate añade 6 pt de relleno por lado; se compensa para respetar los márgenes
doc.leftMargin -= 6; doc.rightMargin -= 6
doc._calc()
# Un título no queda solo al final de la página, pero el párrafo que lo sigue sí puede dividirse
final = []
for e in s:
    if isinstance(e, Paragraph) and e.style.name in ("h1", "h2"):
        final.append(CondPageBreak(2.2 * cm))
    final.append(e)
doc.build(final, onFirstPage=numero, onLaterPages=numero)
print(f"OK -> {SALIDA} ({doc.page} páginas)")
