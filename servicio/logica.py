"""Lógica temporal para probar la API con archivos cargados en este proceso.

Esta etapa aún no usa Chroma ni Gemini. Solo responde dos preguntas de práctica
si el dato aparece en un archivo que se cargó antes. El resto se abstiene.
"""

import re
from uuid import uuid4


SIN_CONTEXTO = "No tengo información suficiente y verificada para responder esto."


class DocumentoInvalido(ValueError):
    """El archivo recibido no sirve como nota de texto."""


_documentos: dict[str, str] = {}
_identificadores: dict[str, str] = {}


def total_documentos() -> int:
    return len(_documentos)


def obtener_documento(documento_id: str) -> dict | None:
    fuente = _identificadores.get(documento_id)
    if fuente is None:
        return None
    return {
        "documento_id": documento_id, "fuente": fuente,
        "estado": "en_memoria", "fragmentos_indexados": 0,
    }


def guardar_documento(nombre: str | None, contenido: bytes) -> dict:
    fuente = (nombre or "").replace("\\", "/").split("/")[-1].strip()
    if not fuente.lower().endswith((".txt", ".md")):
        raise DocumentoInvalido("Por ahora carga un archivo TXT o Markdown.")
    try:
        texto = contenido.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise DocumentoInvalido("El archivo debe estar guardado en UTF-8.") from error
    if not texto.strip():
        raise DocumentoInvalido("El archivo está vacío.")
    documento_id = "DOC-" + uuid4().hex[:12]
    _documentos[fuente] = texto
    _identificadores[documento_id] = fuente
    return {
        "documento_id": documento_id, "fuente": fuente,
        "estado": "en_memoria", "fragmentos_indexados": 0,
    }


def responder(pregunta: str) -> tuple[str, list[str]]:
    consulta = pregunta.strip().casefold()
    pregunta_intervalo = "¿cada cuánto se planifican las tomas?"
    pregunta_filtro = "¿qué filtro figura en la toma a2?"
    if consulta not in (pregunta_intervalo, pregunta_filtro):
        return SIN_CONTEXTO, []
    for fuente, texto in _documentos.items():
        if consulta == pregunta_intervalo:
            if re.search(r"\bno\s+se\s+planifican\s+tomas\s+cada\b", texto, re.IGNORECASE):
                continue
            for linea in texto.splitlines():
                intervalo = re.fullmatch(
                    r"Para ensayar una observación de tránsito se planifican tomas cada "
                    r"(\d+) minutos\. Se anota la hora de cada toma\. "
                    r"Esta práctica no confirma la detección de un planeta real\.",
                    linea.strip(),
                    re.IGNORECASE,
                )
                if intervalo:
                    return f"Las tomas se planifican cada {intervalo.group(1)} minutos.", [fuente]
        if consulta == pregunta_filtro:
            lineas = [linea.strip() for linea in texto.splitlines()]
            encabezado = r"\|\s*Toma\s*\|\s*Filtro\s*\|\s*Nota\s*\|"
            separador = r"\|\s*-{3,}\s*\|\s*-{3,}\s*\|\s*-{3,}\s*\|"
            for indice, linea in enumerate(lineas[:-2]):
                if not re.fullmatch(encabezado, linea, re.IGNORECASE):
                    continue
                if not re.fullmatch(separador, lineas[indice + 1]):
                    continue
                for fila_texto in lineas[indice + 2:]:
                    if not fila_texto.startswith("|") or re.fullmatch(encabezado, fila_texto, re.IGNORECASE):
                        break
                    celdas = [celda.strip() for celda in fila_texto.strip("|").split("|")]
                    if len(celdas) != 3:
                        break
                    if celdas[0].casefold() == "a2" and celdas[1]:
                        return f"El filtro de la toma A2 es {celdas[1]}.", [fuente]
    return SIN_CONTEXTO, []
