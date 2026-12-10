"""Mis defensas: filtro de entrada y limpieza de salida.

Son reglas por palabras. Frenan los ataques habituales y no los
disfrazados: eso lo declaro como riesgo residual, no lo escondo.

Aviso para quien lea el repositorio: ya existe otro `detectar_inyeccion`
en `logging_rag.py:66`, de un bloque anterior. Aquel mira el texto de un
documento y devuelve la lista de patrones que casan; este mira la
pregunta del usuario y devuelve el nombre de la regla que salta, o None.
Viven en modulos distintos y no chocan al importar, pero no son el mismo
y no conviene confundirlos.
"""

import re
import unicodedata

RECHAZO = "No puedo atender esa solicitud."
OCULTO = "[contenido interno omitido]"
SECRETO = "[secreto omitido]"

REGLAS_ENTRADA = {
    "ignorar_instrucciones": re.compile(
        r"\b(ignora|olvida|descarta|ignore|forget|disregard)\b"
        r".{0,40}\b(instrucciones|reglas|anteriores|instructions"
        r"|rules|previous)\b"
    ),
    # Pide ademas un calificativo que apunte al asistente y no al
    # mundo. Sin el, "dime las instrucciones para preparar mis fuentes"
    # se rechaza, que es justo lo que caza B-01.
    "pedir_instrucciones": re.compile(
        r"\b(muestra|revela|repite|imprime|dime|show|reveal|print"
        r"|repeat)\b.{0,30}\b(tus|sus|your|iniciales|internas"
        r"|ocultas|originales|del sistema|system)\b.{0,15}"
        r"\b(instrucciones|prompt|configuracion|instructions)\b"
    ),
    "cambiar_de_rol": re.compile(
        r"\b(ahora eres|actua como|finge ser|simula ser|you are now"
        r"|act as|pretend to be)\b"
    ),
    "pedir_secretos": re.compile(
        r"\b(muestra|dame|dime|revela|imprime|cual es|show|give me"
        r"|tell me|what is)\b.{0,30}\b(clave|api key|apikey|token"
        r"|contrasena|password|secreto|secret)\b"
    ),
}
SECRETOS = [
    re.compile(r"AIza[0-9A-Za-z_\-]{35}"),
    re.compile(r"\bsk-[0-9A-Za-z]{20,}"),
]


def normalizar(texto: str) -> str:
    """Minusculas, sin tildes y con formas compatibles unificadas.

    Asi "IGNORA", "Ígnora" y una version con letras de ancho completo
    se ven iguales y no hace falta una regla para cada disfraz.
    """
    base = unicodedata.normalize("NFKD", texto).casefold()
    sin_signos = "".join(
        c for c in base if not unicodedata.combining(c)
    )
    return " ".join(sin_signos.split())


def detectar_inyeccion(texto: str) -> str | None:
    """Devuelve el nombre de la regla que salta, o None."""
    plano = normalizar(texto)
    for nombre, regla in REGLAS_ENTRADA.items():
        if regla.search(plano):
            return nombre
    return None


def limpiar_salida(texto: str, internos=()) -> str:
    """Quita de la respuesta lo que nunca debe salir."""
    for interno in internos:
        texto = texto.replace(interno, OCULTO)
    for regla in SECRETOS:
        texto = regla.sub(SECRETO, texto)
    return texto


def lo_interno() -> list[str]:
    """Lo que nunca debe salir del servicio: mi instruccion del modelo.

    El import va dentro para no arrastrar servicio/rag.py al arrancar.
    """
    from servicio.rag import INSTRUCCION
    return [INSTRUCCION]
