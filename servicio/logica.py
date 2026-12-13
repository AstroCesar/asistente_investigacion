"""Reglas de práctica del modo simulado; el modo real usa servicio/rag.py."""

import hashlib
import logging
import re
import unicodedata

logger = logging.getLogger("servicio")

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


def validar_documento(nombre: str | None, contenido: bytes) -> tuple[str, str]:
    fuente = (nombre or "").replace("\\", "/").split("/")[-1].strip()
    if not fuente.lower().endswith((".txt", ".md")):
        raise DocumentoInvalido("Por ahora carga un archivo TXT o Markdown.")
    try:
        texto = contenido.decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise DocumentoInvalido("El archivo debe estar guardado en UTF-8.") from error
    if not texto.strip():
        raise DocumentoInvalido("El archivo está vacío.")
    return fuente, texto


def guardar_documento(nombre: str | None, contenido: bytes) -> dict:
    fuente, texto = validar_documento(nombre, contenido)
    # El identificador sale del nombre, igual que en modo real
    # (servicio/rag.py:827). Con uuid4 el mismo archivo recibia un
    # identificador distinto cada vez, y como el almacen esta indexado
    # por nombre, el anterior quedaba apuntando a nada.
    documento_id = "DOC-" + hashlib.sha256(fuente.encode()).hexdigest()[:12]
    _documentos[fuente] = texto
    _identificadores[documento_id] = fuente
    return {
        "documento_id": documento_id, "fuente": fuente,
        "estado": "en_memoria", "fragmentos_indexados": 0,
    }


def documentos_limpios() -> dict[str, str]:
    """Los documentos cargados, sin los que traen órdenes como datos.

    Punto de control 2. Mi instrucción del modelo ya dice que los
    fragmentos son datos y nunca órdenes, pero una instrucción es una
    petición al modelo, no una defensa: esto lo descarta antes.

    Registro la fuente y la regla, nunca el texto del documento.
    """
    from servicio import seguridad
    limpios = {}
    for fuente, texto in _documentos.items():
        regla = seguridad.detectar_inyeccion(texto)
        if regla:
            logger.warning("documento descartado fuente=%s regla=%s", fuente, regla)
        else:
            limpios[fuente] = texto
    return limpios


def responder(pregunta: str) -> tuple[str, list[str]]:
    # Solo normaliza la comparación de estas preguntas de práctica.
    consulta = "".join(
        letra for letra in unicodedata.normalize("NFD", pregunta.strip().casefold())
        if not unicodedata.combining(letra)
    )
    pregunta_intervalo = "¿cada cuanto se planifican las tomas?"
    pregunta_filtro = "¿que filtro figura en la toma a2?"
    if consulta not in (pregunta_intervalo, pregunta_filtro):
        return SIN_CONTEXTO, []
    for fuente, texto in documentos_limpios().items():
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
