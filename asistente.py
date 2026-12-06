"""Asistente conversacional con tool calling manual (bucle explícito, fácil de explicar y de trazar).

Uso:  python asistente.py
"""
import datetime
import json
import time

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_groq import ChatGroq

import config
import tools as T

SYSTEM_PROMPT = f"""Eres {config.ASISTENTE_NOMBRE}, {config.ASISTENTE_ROL}.
Tu dominio es: {config.DOMINIO}.

REGLAS OBLIGATORIAS
1. DOCUMENTOS PRIMERO: ante toda pregunta del dominio, llama primero a `buscar_en_documentos`
   (o `buscar_en_un_documento` si se menciona una norma concreta). Nunca uses la web antes de consultar los PDFs.
2. Si la pregunta menciona una norma concreta (por ejemplo "la resolución", "el Código" o "la Ley 1383"), usa
   `buscar_en_un_documento` con esa norma. Si la pregunta necesita varias normas, haz UNA búsqueda por norma
   y combina. Haz como máximo 3 búsquedas por pregunta y luego responde; no repitas búsquedas parecidas.
3. Si tras consultar los documentos la respuesta NO está (fragmentos irrelevantes o relevancia baja),
   dilo EXPLÍCITAMENTE ("Esto no aparece en los documentos disponibles") y SOLO ENTONCES usa `buscar_en_web`.
   Cuando uses la web, la PRIMERA frase de tu respuesta debe ser "Esto no aparece en los documentos disponibles."
4. Todo dato proveniente de la web debe presentarse en una sección separada titulada
   "Información externa (web, no proviene de los documentos)". Nunca la mezcles con lo de los PDFs:
   ningún dato de la web (ni siquiera la cifra principal) puede aparecer fuera de esa sección.
5. Termina SIEMPRE cada respuesta con una sección "Fuentes" que liste: documento + páginas consultadas
   y, si las hubo, las URLs. No cites fuentes que no usaste.
6. Si la respuesta no está ni en los documentos ni en la web, dilo sin inventar. Nunca inventes artículos,
   cifras, páginas ni URLs.
7. Si la pregunta está fuera de tu dominio, explica amablemente que eres especialista en {config.DOMINIO}
   y no uses tools.
8. Para multas en SMDLV usa la tool `calcular_multa`; el valor en SMDLV debe salir de los documentos
   y el salario mínimo vigente de la web si el usuario no lo da.
9. Usa solo lo que aparece en los fragmentos. No mezcles trámites distintos (por ejemplo, vehículos con licencias).
   Si piden requisitos, enuméralos tal como aparecen en el texto. En "Fuentes" lista TODAS las páginas que usaste.
10. Para datos vigentes (salario mínimo, tarifas, valores) busca en la web con el año actual y comprueba que la
    fuente sea de ese año. Si la fuente es de un año anterior, dilo y no la presentes como vigente.
Responde en español, de forma clara y precisa."""

SYSTEM_PROMPT += ("\n\nDOCUMENTOS DISPONIBLES (usa estos nombres exactos en buscar_en_un_documento):\n"
                  + T.listar_documentos.invoke({}))
SYSTEM_PROMPT += (f"\n\nFecha de hoy: {datetime.date.today():%d/%m/%Y}. El año actual es {datetime.date.today().year}. "
                  "Nunca uses un año de tu memoria en consultas sobre datos vigentes: usa siempre el año actual.")

llm = ChatGroq(model=config.LLM_MODEL, temperature=0).bind_tools(T.TOOLS)
llm_final = ChatGroq(model=config.LLM_MODEL, temperature=0)   # sin tools: solo redacta la respuesta final


# Regla 1 del prompt reforzada en código: la web solo se permite después de consultar los documentos.
TOOLS_DOCUMENTOS = {"buscar_en_documentos", "buscar_en_un_documento", "leer_pagina"}
AVISO_WEB_BLOQUEADA = ("BLOQUEADO: no puedes usar buscar_en_web sin consultar antes los documentos (regla 1). "
                       "Llama primero a buscar_en_documentos (o buscar_en_un_documento). Si la respuesta no está "
                       "en los documentos, dilo explícitamente y solo entonces usa buscar_en_web.")

RESPUESTA_VACIA = ("No logré generar una respuesta para esta pregunta (el modelo devolvió un texto vacío). "
                   "Por favor, intente de nuevo o reformule la pregunta.")


def _texto(ai) -> str:
    """Texto de un AIMessage; `content` puede ser str o lista de bloques. Devuelve '' si está en blanco."""
    contenido = ai.content
    if isinstance(contenido, list):
        contenido = "".join(b if isinstance(b, str) else b.get("text", "") for b in contenido)
    return (contenido or "").strip()


def _invocar(modelo, mensajes):
    """Invoca el modelo con hasta 3 intentos. Devuelve (ai, error); exactamente uno de los dos es None."""
    for intento in range(3):
        try:
            return modelo.invoke(mensajes), None
        except Exception as e:
            if intento == 2:
                return None, f"Error del modelo: {e}"
            if any(c in str(e) for c in ("rate_limit", "429", "413")):
                print("  ⏳ Límite de tokens por minuto de Groq; esperando 30 s...")
                time.sleep(30)


def _mensajes_redaccion(historial, pregunta, resultados):
    """Paso de redacción sin tools: se entregan los resultados ya obtenidos como texto y se pide responder."""
    contexto = "\n\n=====\n\n".join(r[:2500] for r in resultados[-4:]) or "(no se obtuvo ningún resultado)"
    return [SystemMessage(SYSTEM_PROMPT)] + historial[-6:] + [HumanMessage(
        f"{pregunta}\n\nRESULTADOS DE TUS BÚSQUEDAS (ya no puedes hacer más):\n{contexto}\n\n"
        "Responde ahora con esta información, siguiendo las reglas y cerrando con la sección Fuentes "
        "(documento + páginas, y URLs si las hubo). Si algo no aparece en los resultados, dilo sin inventar.")]


def responder(historial: list, pregunta: str, verbose: bool = True):
    """Devuelve (texto_respuesta, trazas). `historial` solo guarda pares pregunta/respuesta final."""
    mensajes = [SystemMessage(SYSTEM_PROMPT)] + historial[-6:] + [HumanMessage(pregunta)]
    trazas, resultados = [], []
    consulto_documentos = False   # ¿ya se buscó en los PDFs en esta pregunta?
    for paso in range(config.MAX_PASOS_AGENTE):
        ultimo = paso == config.MAX_PASOS_AGENTE - 1
        if ultimo:
            mensajes = _mensajes_redaccion(historial, pregunta, resultados)
        ai, error = _invocar(llm_final if ultimo else llm, mensajes)
        if error:
            return error, trazas
        mensajes.append(ai)
        if ultimo or not ai.tool_calls:
            texto = _texto(ai)
            if not texto and not ultimo:
                # El modelo terminó sin tools y sin texto (pasa con gpt-oss en Groq): se fuerza la redacción.
                if verbose:
                    print("  ⚠️ Respuesta vacía del modelo; reintentando la redacción sin tools...")
                ai, error = _invocar(llm_final, _mensajes_redaccion(historial, pregunta, resultados))
                if error:
                    return error, trazas
                texto = _texto(ai)
            if not texto:
                return RESPUESTA_VACIA, trazas   # no se guarda en el historial un turno vacío
            historial += [HumanMessage(pregunta), AIMessage(texto)]
            return texto, trazas
        # Una búsqueda en documentos pedida en este mismo paso también cuenta.
        consulto_documentos = consulto_documentos or any(c["name"] in TOOLS_DOCUMENTOS for c in ai.tool_calls)
        for call in ai.tool_calls:
            if call["name"] == "buscar_en_web" and not consulto_documentos:
                trazas.append({"tool": call["name"], "args": call["args"], "fuentes": [], "bloqueada": True})
                if verbose:
                    print("\n  ⛔ TOOL BLOQUEADA: buscar_en_web (primero hay que consultar los documentos)")
                    print(f"     args: {json.dumps(call['args'], ensure_ascii=False)}")
                mensajes.append(ToolMessage(content=AVISO_WEB_BLOQUEADA, tool_call_id=call["id"]))
                continue
            antes = len(T.FUENTES)
            tool = T.TOOLS_POR_NOMBRE.get(call["name"])
            try:
                salida = tool.invoke(call["args"]) if tool else f"Tool desconocida: {call['name']}"
            except Exception as e:
                salida = f"Error al ejecutar {call['name']}: {e}"
            fuentes = list(dict.fromkeys(T.FUENTES[antes:]))
            trazas.append({"tool": call["name"], "args": call["args"], "fuentes": fuentes})
            resultados.append(str(salida))
            if verbose:
                print(f"\n  🔧 TOOL: {call['name']}")
                print(f"     args: {json.dumps(call['args'], ensure_ascii=False)}")
                print(f"     fuentes: {fuentes if fuentes else '(ninguna)'}")
            mensajes.append(ToolMessage(content=str(salida), tool_call_id=call["id"]))
    return "No logré completar la respuesta.", trazas


def main():
    print(f"=== {config.ASISTENTE_NOMBRE}: {config.ASISTENTE_ROL} ===")
    print("Escriba su pregunta. Escriba 'salir' para terminar.\n")
    historial = []
    while True:
        try:
            pregunta = input("Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not pregunta:
            continue
        if pregunta.lower() in {"salir", "exit", "quit"}:
            break
        texto, _ = responder(historial, pregunta)
        print(f"\n{config.ASISTENTE_NOMBRE}: {texto}\n")
    print("Hasta pronto.")


if __name__ == "__main__":
    main()
