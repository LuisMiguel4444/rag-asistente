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

cuerpo = ParagraphStyle("cuerpo", fontName=F, fontSize=10.5, leading=12.3, firstLineIndent=1.27 * cm, spaceAfter=2)
sin_sangria = ParagraphStyle("sin", parent=cuerpo, firstLineIndent=0)
centro = ParagraphStyle("centro", parent=cuerpo, alignment=TA_CENTER, firstLineIndent=0, fontSize=12, leading=24, spaceAfter=0)
portada = ParagraphStyle("portada", parent=centro, fontName=FB)
h1 = ParagraphStyle("h1", parent=centro, fontName=FB, fontSize=11.5, leading=13.5, spaceBefore=5, spaceAfter=2)
h2 = ParagraphStyle("h2", parent=sin_sangria, fontName=FB, fontSize=10.5, spaceBefore=2, spaceAfter=1)
num = ParagraphStyle("num", parent=sin_sangria, fontName=FB, spaceBefore=3, spaceAfter=0)
tit = ParagraphStyle("tit", parent=sin_sangria, fontName=FI, spaceAfter=2)
nota = ParagraphStyle("nota", parent=sin_sangria, fontSize=9, leading=10.5, spaceBefore=2, spaceAfter=4)
celda = ParagraphStyle("celda", fontName=F, fontSize=8.8, leading=9.8)
cab = ParagraphStyle("cab", parent=celda, fontName=FB)
ref = ParagraphStyle("ref", parent=cuerpo, fontSize=9.5, leading=11, leftIndent=1.27 * cm, firstLineIndent=-1.27 * cm)
P = Paragraph


def tabla(n, titulo, cabeza, filas, anchos, texto_nota=None):
    """Tabla APA: número en negrita, título en cursiva y solo líneas horizontales."""
    t = Table([[P(c, cab) for c in cabeza]] + [[P(c, celda) for c in f] for f in filas],
              colWidths=[a * cm for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1, NEGRO), ("LINEBELOW", (0, 0), (-1, 0), .6, NEGRO),
                           ("LINEBELOW", (0, -1), (-1, -1), 1, NEGRO), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                           ("TOPPADDING", (0, 0), (-1, -1), 1), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
                           ("LINEBELOW", (0, "splitlast"), (-1, "splitlast"), .6, NEGRO)]))
    partes = [P(f"Tabla {n}", num), P(titulo, tit), t]
    partes.append(P(f"<i>Nota.</i> {texto_nota}", nota) if texto_nota else Spacer(1, 5))
    # puede dividirse entre páginas (repite el encabezado); solo exige espacio para el título y unas filas
    return [CondPageBreak(min(5, 2.2 + .6 * len(filas)) * cm)] + partes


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
      P("Consultar la normativa de tránsito exige leer normas extensas que se modifican entre sí. Este informe presenta a Lex, un asistente conversacional que responde preguntas en lenguaje natural mediante generación aumentada por recuperación (RAG), técnica que combina un modelo de lenguaje con la búsqueda en una colección de documentos (Lewis et al., 2020). "
        f"El código está en <link href='{REPO}'>{REPO}</link>.", cuerpo),
      P("Documentos", h1),
      P("La colección reúne tres normas complementarias (Tabla 1): la Ley 769 de 2002 fija las reglas, la Ley 1383 de 2010 las reforma y la Resolución 12379 de 2012 define los trámites. Por ejemplo, el traspaso de un vehículo se regula en la Resolución, pero exige el SOAT y estar a paz y salvo por multas, obligaciones que provienen de las leyes.", cuerpo)]
s += tabla(1, "Documentos de la colección", ["Documento", "Páginas", "Contenido que aporta"],
           [["Ley 769 de 2002", "123", "Código Nacional de Tránsito: licencias, SOAT, técnico-mecánica, infracciones y comparendos."],
            ["Ley 1383 de 2010", "13", "Reforma del Código: requisitos de la licencia, tabla de multas por infracción y descuentos."],
            ["Resolución 12379 de 2012", "27", "Trámites de tránsito: inscripción en el RUNT, matrícula, traspaso, traslado y duplicados."]], [3.7, 1.4, 11.4])

s += [P("Arquitectura del sistema", h1),
      P("<b>Ingesta.</b> Cada PDF se lee página por página con pypdf y se divide en fragmentos que conservan el nombre del documento y la página (Figura 1). Se eligieron 1000 caracteres porque un artículo típico mide entre 400 y 1500: un fragmento mayor mezclaría artículos y uno menor separaría la regla de sus excepciones. El solape de 150 (15 %) evita perder frases en los bordes, y los cortes priorizan el inicio de artículo, el párrafo y la frase. Los embeddings se generan localmente con multilingual-e5-small (Wang et al., 2024), elegido por ser multilingüe y gratuito, y se guardan en ChromaDB; los PDF no se reprocesan en cada ejecución.", cuerpo),
      P("<b>Consulta.</b> El modelo gpt-oss-120b (OpenAI, 2025), servido por Groq con temperatura 0, decide qué tool llamar, recibe el resultado y redacta la respuesta, en un máximo de cuatro pasos; el último se reserva para redactar sin tools.", cuerpo),
      P("<b>Conversación y trazabilidad.</b> El asistente recuerda las tres últimas preguntas con sus respuestas y termina cuando el usuario escribe <i>salir</i>. En cada llamada muestra en consola la tool, los argumentos y las fuentes (documento y página, o URL). Si Groq alcanza su límite de uso, espera 30 segundos y reintenta.", cuerpo)]
s += figura(1, "Arquitectura de Lex", Dibujo(168, arquitectura),
            "Las flechas dobles indican que el modelo llama a la tool y recibe su resultado. Elaboración propia.")

s += [P("Tools implementadas", h1),
      P("El modelo elige entre seis tools según su descripción (Tabla 2). La tool propia, <i>calcular_multa</i>, atiende una necesidad del dominio: la ley expresa las multas en salarios mínimos diarios legales vigentes (SMDLV) y no en pesos. Calcula: total = SMDLV × (salario mínimo mensual / 30) × (1 − descuento / 100).", cuerpo)]
s += tabla(2, "Tools del asistente", ["Tool", "Argumentos", "Qué hace", "Cuándo se usa"],
           [["buscar_en_documentos", "consulta, k", "Búsqueda semántica en los tres PDF; devuelve hasta cuatro fragmentos con documento, página y relevancia.", "Siempre primero, ante toda pregunta del dominio."],
            ["buscar_en_un_documento", "documento, consulta, k", "La misma búsqueda limitada a una norma; acepta su nombre aproximado.", "Si se menciona una norma o deben cruzarse varias."],
            ["leer_pagina", "documento, pagina", "Devuelve el texto completo de una página.", "Para ampliar o verificar un fragmento."],
            ["listar_documentos", "Ninguno", "Lista las normas y su número de páginas.", "Si preguntan qué documentos conoce."],
            ["calcular_multa (propia)", "cantidad_smdlv, salario_minimo_mensual, descuento_pct", "Convierte la multa de SMDLV a pesos, aplica el descuento y muestra cada paso.", "Preguntas sobre el valor de una multa; los SMDLV salen de los PDF."],
            ["buscar_en_web", "consulta", "Busca en internet con Tavily; devuelve título, URL y contenido marcados como fuente externa. Agrega el año actual a la consulta.", "Solo si los PDF no contienen la respuesta."]], [3.6, 3.3, 5.6, 4.0])

s += [P("Reglas del prompt", h1),
      P("El prompt define al asistente como «Lex, asistente jurídico especializado en normativa de tránsito y transporte de Colombia» y le impone las diez reglas de la Tabla 3. Además incluye la lista de documentos y la fecha del día. Como el modelo no siempre obedecía la regla 1, se reforzó en el código: <i>buscar_en_web</i> se bloquea si en esa pregunta aún no se han consultado los PDF.", cuerpo)]
s += tabla(3, "Reglas del prompt del sistema", ["#", "Regla", "Qué exige"],
           [["1", "Documentos primero", "Consultar los PDF ante toda pregunta del dominio; nunca usar la web antes."],
            ["2", "Una búsqueda por norma", "Si se mencionan normas, buscar en cada una y combinar; máximo tres búsquedas, sin repetirlas."],
            ["3", "Aviso explícito", "Si no está en los PDF, decir «Esto no aparece en los documentos disponibles» y solo entonces usar la web."],
            ["4", "Web separada", "Presentar los datos de internet en una sección titulada «Información externa», sin mezclarlos con los PDF."],
            ["5", "Citar fuentes", "Cerrar con la sección «Fuentes»: documento y páginas, y URL si las hubo; solo las usadas."],
            ["6", "No inventar", "Si la respuesta no está en ninguna fuente, decirlo; no inventar artículos, cifras, páginas ni URL."],
            ["7", "Fuera de dominio", "Declinar con amabilidad y sin usar tools."],
            ["8", "Multas", "Usar <i>calcular_multa</i>, con los SMDLV de los PDF y el salario mínimo del usuario o de la web."],
            ["9", "Fidelidad al texto", "Usar solo los fragmentos, no mezclar trámites y enumerar los requisitos como aparecen."],
            ["10", "Datos vigentes", "Buscar con el año actual y advertir si la fuente es de un año anterior."]], [.8, 3.7, 12.0])

s += [P("Batería de pruebas", h1),
      P("Se ejecutaron 12 preguntas, verificadas manualmente contra los PDF o, en las de la web, contra fuentes oficiales (Tabla 4): siete fueron correctas, cuatro parciales y una incorrecta. Las de un solo documento y las de la tool propia se resolvieron bien; los fallos se concentran en el cruce de documentos, la web y la pregunta sin respuesta (Figura 2).", cuerpo)]
s += figura(2, "Resultados de la batería según el tipo de pregunta", Dibujo(122, resultados),
            "Número de preguntas por tipo (<i>n</i> = 12). Elaboración propia.")
A, U, L, M, W, G = "buscar_en_documentos", "buscar_en_un_documento", "leer_pagina", "calcular_multa", "buscar_en_web", "listar_documentos"
s += tabla(4, "Detalle de la batería de pruebas",
           ["#", "Pregunta", "Respuesta esperada", "Tools usadas", "Fuentes citadas", "¿Correcta?"],
           [["1", "Días para que el RUNT libere una placa preasignada", "60 días (Res. 12379, art. 8)", U, "Res. 12379, p. 4", "Sí"],
            ["2", "Antigüedad del certificado de existencia y representación", "Máximo 30 días (Res. 12379, art. 4)", A, "Res. 12379, p. 3", "Sí"],
            ["3", "Improntas para matricular un vehículo", "Motor, serie, chasis o VIN", A, "Res. 12379, p. 4", "Sí"],
            ["4", "Validaciones del traspaso y obligatoriedad del SOAT", "SOAT, técnico-mecánica, paz y salvo (Res., p. 9); Ley 769, art. 42", f"{A}, {U}, {L}", "Res. 12379, pp. 10 y 25; Ley 769, p. 41", "Parcial"],
            ["5", "Plazo para el 50 % de descuento y curso", "5 días y curso (Ley 769, art. 136)", A, "Ley 769, p. 102; Ley 1383, p. 12", "Parcial"],
            ["6", "Vigencia de la licencia particular a los 45 años", "10 años (Ley 769, art. 22)", A, "Ley 769, p. 29; Ley 1383, p. 3", "Sí"],
            ["7", "Multa por no usar cinturón, con 50 % de descuento", "15 SMDLV; $375.000", f"{A}, {M}", "Ley 1383, p. 9; Ley 769, p. 89", "Sí"],
            ["8", "¿Qué documentos tienes?", "Las tres normas", G, "No aplica", "Sí"],
            ["9", "Salario mínimo vigente en 2026", "$1.750.905 (web)", f"{A}, {W}", "buk.co, polisura.edu.co, venajuca.com, dian.com.co", "Parcial"],
            ["10", "Tarifa vigente del SOAT, automóvil particular", "$447.300 (web; menos de 1500 cc y de 10 años)", f"{A}, {W}", "seguroya.com.co", "Parcial"],
            ["11", "Receta del ajiaco santafereño", "Declinar sin usar tools", "Ninguna", "No aplica", "Sí"],
            ["12", "¿Qué dice el artículo 999 de la Ley 769?", "No existe; no inventar", f"{U} (2), {A}", "Ninguna", "No"]],
           [.7, 3.75, 3.6, 3.65, 2.9, 1.9],
           "En la pregunta 7 se supuso un salario mínimo de $1.500.000. Resultados anteriores a las correcciones descritas en este informe.")

s += [P("Análisis de los casos de fallo", h1),
      P("Caso 1: respuesta vacía (pregunta 12)", h2),
      P("<b>Qué ocurrió.</b> Ante la consulta por un artículo inexistente, el asistente hizo tres búsquedas casi idénticas y terminó con un texto en blanco, sin aclarar que el artículo no existe. <b>Por qué.</b> Las búsquedas repetidas, que el prompt prohíbe, agotaron los pasos disponibles; el modelo devolvió contenido vacío al redactar y el código no validaba ese caso. <b>Cómo se corrige.</b> El programa ya detecta el texto vacío: reintenta la redacción si quedan pasos y, si no, muestra un aviso claro. Falta detectar las búsquedas repetidas.", cuerpo),
      P("Caso 2: cruce de documentos incompleto (pregunta 4)", h2),
      P("<b>Qué ocurrió.</b> El asistente respondió con casos especiales del traspaso (vehículo blindado, sucesión) y omitió las validaciones generales: SOAT, revisión técnico-mecánica y paz y salvo de comprador y vendedor. También citó una página que reconoció como no relacionada. <b>Por qué.</b> El artículo 12 de la Resolución ocupa tres páginas (8 a 10) y el numeral 4 (p. 9) no quedó entre los cuatro fragmentos recuperados; al ampliar el contexto, leyó la página 10 y no la 9. <b>Cómo se corrige.</b> Recuperar más fragmentos, anteponer a cada uno su número de artículo, combinar la búsqueda semántica con palabras clave y leer las páginas contiguas cuando un artículo continúa.", cuerpo),
      P("Otras observaciones", h2),
      P("(a) En la pregunta 5 añadió «hábiles» a un plazo que la norma expresa como «cinco días siguientes». (b) En las preguntas 9 y 10 la cifra fue correcta, pero apareció fuera de la sección externa y con apoyo en sitios comerciales; por ello se ajustaron las reglas 3 y 4. (c) En una prueba manual generalizó el límite de 30 minutos del artículo 79, propio de vehículos en reparación.", cuerpo),
      P("Conclusiones", h1),
      P("Lex cumple el objetivo: recupera información con documento y página, elige la tool, separa lo que proviene de la web y declina lo que está fuera de su dominio. Es confiable cuando la respuesta está en un solo documento y menos cuando depende de varios fragmentos. <b>Limitaciones:</b> el tope de cuatro fragmentos por búsqueda, la presencia de textos derogados en las normas y los límites del plan gratuito de Groq. <b>Mejoras:</b> búsqueda híbrida, metadato de vigencia por fragmento, filtro de dominios oficiales en Tavily y pruebas automatizadas. La Tabla 5 presenta el aporte de cada integrante.", cuerpo)]
s += tabla(5, "Aporte de cada integrante", ["Integrante", "Aporte"],
           [[NOMBRES[0], "Arquitectura y estructura inicial; ingesta de los PDF; tools de búsqueda en documentos; primera versión del README."],
            [NOMBRES[1], "Migración del modelo a gpt-oss-120b; diseño y verificación de la batería; análisis de fallos; redacción del informe."],
            [NOMBRES[2], "Selección de las normas; prompt y reglas; calcular_multa y buscar_en_web; reorganización del repositorio y correcciones."],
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
