"""Compruebo que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecanicas: ven cifras en digitos, nombres de documento y
respuestas sin ningun fragmento. No ven una afirmacion agregada sin
cifras ni una cifra escrita con letras. Lo dejo dicho aqui porque
prefiero declarar el hueco a que alguien suponga que no lo hay.

No importo nada de la cadena, para poder probarlo solo. Leo las mismas
claves que usan mis fragmentos, "texto" y "fuente" (ver
servicio/rag.py).
"""

import re

CIFRAS = re.compile(r"\d+")
DOCUMENTOS = re.compile(r"[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacia si cuadra."""
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(
            ("sin_respaldo", "responde sin ningun fragmento")
        )
    apoyo = " ".join(f["texto"] for f in fragmentos)
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    # Busco las cifras despues de quitar los nombres de documento:
    # mis fuentes llevan el anio en el nombre (geisler_2025_capos.md) y
    # cada cita legitima contaria como cifra inventada.
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(
                ("cifra_inventada", f"{cifra} no esta en el apoyo")
            )
    fuentes = {f["fuente"] for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre not in fuentes:
            problemas.append(
                ("fuente_inventada", f"{nombre} no se recupero")
            )
    return problemas
