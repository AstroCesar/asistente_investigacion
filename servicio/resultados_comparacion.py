"""Detecta mediciones con incertidumbre para conservar su contexto documental."""

import re


NUMERO = r"[+\-−]?\d+(?:[.,]\d+)?(?:[eE][+\-]?\d+)?"
ESPACIO = r"[\s${}]*"
MEDICION = re.compile(rf"(?P<valor>{NUMERO}){ESPACIO}(?:\\+pm|±|\+/-){ESPACIO}(?P<incertidumbre>\d+(?:[.,]\d+)?(?:[eE][+\-]?\d+)?)")


def _misma_clausula(texto, mencion, medicion):
    if mencion.start() < medicion.start():
        inicio, fin = mencion.end(), medicion.start()
    else:
        inicio, fin = medicion.end(), mencion.start()
    enlace = re.sub(r"https?://[^\s)]+", "", texto[inicio:fin])
    # La cercanía sola mezcla cantidades enumeradas en la misma oración.
    # Las comas, punto y coma y cambios de oración cierran esta asociación.
    return len(enlace) <= 180 and not re.search(r"[,;!?]|\n\s*\n|\.(?:\s|$)", enlace)


def mediciones(unidad, anclas):
    """Asocia el par numérico a una mención cercana de la propiedad, no al objeto."""
    from servicio.recuperacion import terminos

    texto = unidad["texto"]
    claves = set(anclas)
    for sigla, expansion in unidad.get("siglas", {}).items():
        if set(terminos(expansion)) & anclas:
            claves.update((sigla, sigla + "s"))
    menciones = [m for clave in claves for m in re.finditer(rf"\b{re.escape(clave)}\b", texto, re.I)]
    if not menciones:
        return []
    resultados = []
    for m in MEDICION.finditer(texto):
        if any(_misma_clausula(texto, n, m) for n in menciones):
            resultados.append({"valor": m["valor"], "incertidumbre": m["incertidumbre"],
                               "literal": m.group(), "inicio": m.start(), "fin": m.end()})
    return resultados


def elegir(opciones, anclas, scores):
    """Reserva un pasaje cuantitativo, incluidas comparaciones citadas en la introducción."""
    candidatos = []
    for u in opciones:
        if u.get("seccion_tipo") == "bibliografia" or (u.get("es_tabla") and not u.get("tabla_completa")):
            continue
        datos = mediciones(u, anclas)
        if not datos:
            continue
        distintos = {(d["valor"], d["incertidumbre"]) for d in datos}
        anios = set(re.findall(r"\b(?:19|20)\d{2}\b", u["texto"]))
        candidatos.append((len(distintos), min(2, len(anios)), scores[u["id"]], -u["ordinal"], u, datos))
    if not candidatos:
        return None
    _, _, _, _, u, datos = max(candidatos, key=lambda x: x[:4])
    # El contexto conserva el bloque original y su continuación habitual.
    # Una frase recortada puede perder el autor, el año o la incertidumbre.
    u.pop("foco", None)
    u["aspecto_comparacion"] = "resultados"
    u["resultados_detectados"] = datos
    return u
