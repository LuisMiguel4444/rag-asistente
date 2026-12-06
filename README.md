# Lex – Asistente RAG multi-documento con tools y búsqueda web

Asistente conversacional que responde preguntas sobre **normativa de tránsito de Colombia** a partir de una colección de PDFs.
Decide por sí mismo qué _tool_ usar (documentos, web con Tavily o tools propias) y cita siempre sus fuentes.

> Taller final – Aprendizaje Automático I – Especialización en Programación para Ciencia de Datos, UPTC.

## Integrantes y aportes

| Integrante | Aporte |
| --- | --- |
| Luis Miguel Rodriguez Barreto ([@LuisMiguel4444](https://github.com/LuisMiguel4444)) | Diseño de la arquitectura y estructura inicial del proyecto; ingesta de los PDFs (lectura página por página, chunking 1000/150, embeddings y ChromaDB); tools de búsqueda en documentos (`buscar_en_documentos`, `buscar_en_un_documento`, `leer_pagina`); primera versión del README. |
| David Leonardo Rojas Leon ([@DavidLeoRojas](https://github.com/DavidLeoRojas)) | Migración del modelo de Groq a `gpt-oss-120b`; diseño de la batería de 12 preguntas y verificación de las respuestas contra los PDFs; análisis de los casos de fallo; redacción del informe técnico. |
| Diomer Alfonso Sandoval Alarcon ([@D10M3R](https://github.com/D10M3R)) | Selección de las tres normas y análisis de cómo se complementan; prompt del sistema y reglas del asistente (citar fuentes, usar la web solo como último recurso); tool propia `calcular_multa` y búsqueda web con Tavily; reorganización del repositorio y corrección de la respuesta vacía. |
| Todos | Pruebas del asistente, revisión del código y del informe, y preparación de la sustentación. |

## Documentos usados

| #   | Documento                           | Páginas | Fuente                                                                                                                                                 | Aporte                                                                                                                               |
| --- | ----------------------------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| 1   | `docs/Ley-769-de-2002.pdf`          | 123     | Código Nacional de Tránsito Terrestre, versión consolidada de Lexbase (incluye notas de modificación y «texto anterior») — [descargar](https://bogota.gov.co/sites/default/files/tys/2017/11/Ley-769-de-2002.pdf) (publicado por la Alcaldía de Bogotá) | Marco general: licencias, seguros obligatorios (SOAT), revisión técnico-mecánica, infracciones, multas y procedimiento de comparendo |
| 2   | `docs/Ley_1383_de_2010.pdf`         | 13      | Función Pública, EVA Gestor Normativo — [descargar](https://www.funcionpublica.gov.co/eva/gestornormativo/norma_pdf.php?i=39180)                                                                                    | Reforma al Código: requisitos y vigencia de la licencia, tabla de multas A–E (SMLDV), reducción de multas                            |
| 3   | `docs/RESOLUCION_12379_DE_2012.pdf` | 27      | Ministerio de Transporte — [descargar](https://tramites1.suit.gov.co/registro-web/suit_descargar_archivo?A=129761) (publicado en el SUIT, Función Pública)                                                                                                 | Trámites ante organismos de tránsito: inscripción RUNT, matrícula, traspaso, traslado, duplicados                                    |
|     | **Total**                           | **163** |                                                                                                                                                        |                                                                                                                                      |

**Cómo se complementan:** la Ley 769 fija las reglas generales, la Ley 1383 las reforma (multas, licencias) y la Resolución 12379 define el procedimiento y los requisitos de los trámites. Por ejemplo, el traspaso de un vehículo (Res. 12379, art. 12) exige SOAT y paz y salvo de multas, que se definen en la Ley 769 y la Ley 1383.

> ⚠️ **Limitación conocida:** la Ley 769 consolidada incluye, junto al texto vigente de cada artículo, el «texto anterior» de versiones previas, y la Ley 1383 contiene redacciones que luego fueron modificadas (por ejemplo, vigencia de la licencia, art. 6 de la Ley 1383 frente al art. 22 de la Ley 769 modificado por el Decreto 19 de 2012). Esto puede generar respuestas con la versión equivocada; ver el análisis de casos de fallo en `informe/`.

## Arquitectura

```mermaid
flowchart LR
    subgraph Ingesta [ingest.py - una sola vez]
        A[PDFs en docs/] --> B[pypdf: página por página]
        B --> C[Chunking 1000/150 + metadatos documento y página]
        C --> D[Embeddings multilingual-e5-small]
        D --> E[(ChromaDB persistente)]
    end
    subgraph Chat [asistente.py]
        U[Usuario] --> L[LLM Groq gpt-oss-120b]
        L -- decide tool --> T1[buscar_en_documentos / buscar_en_un_documento / leer_pagina / listar_documentos]
        L -- decide tool --> T2[calcular_multa - tool propia]
        L -- solo si no está en PDFs --> T3[buscar_en_web - Tavily]
        T1 --> E
        T1 & T2 & T3 --> L
        L --> R[Respuesta + Fuentes]
    end
```

## Tools

| Tool                     | Función                                                                                 |
| ------------------------ | --------------------------------------------------------------------------------------- |
| `buscar_en_documentos`   | Búsqueda semántica en toda la colección (devuelve documento, página, relevancia)        |
| `buscar_en_un_documento` | Búsqueda restringida a un PDF                                                           |
| `leer_pagina`            | Texto completo de una página                                                            |
| `listar_documentos`      | Catálogo de documentos                                                                  |
| `calcular_multa`         | **Tool propia**: convierte SMDLV a pesos (SMDLV = SMMLV/30) con descuento opcional      |
| `buscar_en_web`          | Tavily (`langchain-tavily`, `TavilySearch`), solo si los PDFs no contienen la respuesta |

## Decisiones de diseño

- **chunk_size = 1000 caracteres (~250 tokens):** un artículo normativo típico mide entre 400 y 1500 caracteres; con 1000 cada chunk conserva un tema completo sin diluir el significado en el embedding. Chunks más grandes mezclan artículos distintos; más pequeños separan la regla de sus excepciones.
- **chunk_overlap = 150 (15 %):** evita perder frases que caen en el borde entre dos chunks sin duplicar demasiado el índice.
- **Separadores:** se intenta cortar primero en `ARTÍCULO`, luego párrafo, luego frase.
- **Metadatos:** `documento`, `pagina` (1-indexada, la del PDF) y `chunk` en cada fragmento, para citar y para `leer_pagina`.
- **Embeddings:** `intfloat/multilingual-e5-small`, local, gratuito y bueno en español (usa prefijos `query:`/`passage:`).
- **Persistencia:** ChromaDB en `chroma_db/`; `ingest.py` no reprocesa si ya existe.
- **Bucle de tools manual** (no un agente prediseñado): hace explícito qué se llama y permite la trazabilidad.

## Instalación y ejecución

```bash
git clone <URL_DEL_REPO> && cd <repo>
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # y escriba GROQ_API_KEY y TAVILY_API_KEY
# copie sus PDFs en docs/
python ingest.py                 # crea la base vectorial (solo la primera vez; --rebuild para rehacerla)
python asistente.py              # chat; escriba "salir" para terminar
python run_bateria.py            # ejecuta preguntas.json y genera informe/resultados_bateria.md
```

Claves gratuitas: Groq en console.groq.com, Tavily en app.tavily.com. **Nunca** suba `.env`.

## Ejemplo de uso

Transcripción real de una ejecución de `python asistente.py`. Las líneas 🔧 TOOL son la traza que imprime el asistente: qué tool llamó, con qué argumentos y qué fuentes devolvió. El saludo se responde sin tools; la pregunta de tránsito consulta primero los PDFs.

```
Tú: hola

Lex: ¡Hola! Soy Lex, tu asistente especializado en normativa de tránsito y transporte de Colombia. Estoy aquí para ayudarte con cualquier duda que tengas sobre el Código Nacional de Tránsito, licencias de conducción, comparendos, sanciones y trámites relacionados. ¿En qué puedo asistirte hoy?

Tú: quiero conocer cuanto tiempo puedo pertanecer estacionado en via publica sin problema

  🔧 TOOL: buscar_en_documentos
     args: {"consulta": "tiempo máximo estacionamiento vía pública", "k": 5}
     fuentes: ['Ley-769-de-2002.pdf, pág. 55', 'Ley-769-de-2002.pdf, pág. 70', 'Ley-769-de-2002.pdf, pág. 57']

  🔧 TOOL: buscar_en_un_documento
     args: {"consulta": "tiempo máximo estacionamiento", "documento": "RESOLUCION_12379_DE_2012.pdf", "k": 5}
     fuentes: ['RESOLUCION_12379_DE_2012.pdf, pág. 4', 'RESOLUCION_12379_DE_2012.pdf, pág. 25', 'RESOLUCION_12379_DE_2012.pdf, pág. 21']
```

**Lex:**

> *Tiempo máximo de estacionamiento en vía pública*
>
> En la normativa nacional (Código Nacional de Tránsito – Ley 769 de 2002) no se establece un límite de tiempo general para permanecer estacionado en la vía pública. Lo que sí se regula son las condiciones y los lugares donde el estacionamiento está permitido y las restricciones específicas en zonas donde está prohibido.
>
> | Norma | Disposición | Interpretación |
> |-------|-------------|----------------|
> | *Artículo 75* (pág. 55) | “En vías urbanas donde esté permitido el estacionamiento, se podrá hacerlo sobre el costado autorizado… a una distancia mínima de cinco (5) metros de la intersección.” | El estacionamiento está permitido siempre que se respete la ubicación señalizada; no se menciona un tiempo máximo. |
> | *Artículo 79* (pág. 57) | “Cuando corresponda a zonas de estacionamiento prohibido, sólo podrá permanecer el tiempo necesario para su remolque, que no podrá ser superior a *treinta (30) minutos*.” | En zonas donde el estacionamiento está prohibido (por señalización o normativa local), el vehículo solo puede permanecer el tiempo estrictamente necesario para su remolque, con un tope de 30 min. |
> | *Artículo 79* (pág. 57) – párrafo sobre reparaciones | “No se deben reparar vehículos en vías públicas… salvo emergencias… el vehículo se estacionará…”. | La reparación de vehículos en la vía pública está permitida solo en casos de emergencia y bajo condiciones especiales; no se fija un tiempo, pero la permanencia está supeditada a la urgencia. |
>
> ### ¿Qué implica esto para el conductor?
>
> 1. *En zonas donde el estacionamiento está permitido* (según la señalización municipal o distrital) no existe un límite de tiempo establecido por la Ley 769; sin embargo, la autoridad de tránsito local puede regularlo mediante señales específicas (por ejemplo, “estacionamiento máximo 2 h”).
> 2. *En zonas de estacionamiento prohibido* (señalizadas como “No estacionar”, “Estacionamiento prohibido”, etc.) la única excepción es la remoción del vehículo, y esa remoción no puede exceder de *30 minutos*.
> 3. *Para reparaciones de emergencia* el vehículo debe quedar en la posición más segura y con señalización adecuada; la permanencia está limitada al tiempo estrictamente necesario para la reparación o el remolque.
>
> ### Recomendación práctica
>
> - *Verifique siempre la señalización* del lugar donde piensa estacionar. Si la señal indica un límite de tiempo (por ejemplo, “máx 2 h”), ese es el tiempo que debe respetar.
> - *En ausencia de señalización específica*, la permanencia no está limitada por la normativa nacional, pero debe evitarse el estacionamiento prolongado que pueda entorpecer la circulación o generar molestias a la comunidad.
> - *En zonas prohibidas*, si necesita detenerse por una emergencia, asegúrese de que la permanencia no supere los 30 minutos y coloque las señales de advertencia requeridas.
>
> ---
>
> *Fuentes*
>
> - Ley-769-de-2002.pdf, Artículo 75, pág. 55.
> - Ley-769-de-2002.pdf, Artículo 79, pág. 57.

**Análisis del ejemplo:** el asistente consultó primero los PDFs, no usó la web y citó documento y página. La conclusión principal es correcta: la Ley 769 no fija un tiempo máximo general de estacionamiento. Sin embargo, el límite de 30 minutos del artículo 79 se refiere a un vehículo **varado o en reparación** en una zona de estacionamiento prohibido, no a cualquier vehículo estacionado; el punto 2 y la fila del artículo 79 lo presentan de forma más general de lo que dice la norma. Es el mismo tipo de error descrito en el informe («Análisis de los casos de fallo», «Otras observaciones», literal c).

## Batería de pruebas e informe

- Preguntas y respuestas esperadas (verificadas contra los PDFs, con página): [`preguntas.json`](preguntas.json) — 12 preguntas que cubren los 5 tipos exigidos (un documento, cruce de documentos, tool propia, web, fuera de dominio) más una pregunta sin respuesta.
- Resultados de la ejecución: `informe/resultados_bateria.md` (se genera con `python run_bateria.py`; la columna «¿Correcta?» se marca a mano).
- Informe técnico: [`informe/`](informe/).

## Uso de inteligencia artificial

Se usó Claude (Anthropic) para generar el esqueleto del código; el grupo revisó, probó y adaptó cada módulo. (Ajustar a la realidad del grupo.)
