"""Reserva evidencia de métodos e incertidumbres sobre la propiedad comparada."""

from collections import Counter
import math
import re


# Son funciones del pasaje, no propiedades científicas ni nombres del catálogo.
ASPECTOS = {
    "metodos": ((r"\bcorrect\w*", 3), (r"\b(?:method|technique|pipeline|metod|tecnic|procedim)\w*", 2),
                (r"\b(?:measur|determin|deriv|medic|medid|estim)\w*", 1)),
    "calibraciones": ((r"\bcalibr\w*", 3), (r"\b(?:scale|standard|escala|patron)\w*", 2)),
    "incertidumbres": ((r"\b(?:uncertain|systematic|bias|offset|precision|accuracy|error|incertid|sesgo)\w*", 2),),
    "muestra": ((r"\b(?:sample|sampling|selection|reliab|quality|muestra|muestreo|selecc|calidad)\w*", 2),),
}
GENERICOS = set("comparison compare comparing differences difference comparacion comparar limit limitations "
                "limitation limits observational uncertainties uncertainty errors systematic method methods "
                "measurement measurements measured studies study research analysis results loaded "
                "limitations limitaciones diferencias mediciones incertidumbres metodos trabajos".split())


def _frases(texto):
    # No corta decimales ni los puntos internos de una URL.
    return list(re.finditer(r".+?(?:(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚ¿])|\n\s*\n|\Z)", texto, re.S))


def objetos_consulta(consultas):
    """Identificadores alfanuméricos, incluidos compuestos con guiones o espacios."""
    from servicio.recuperacion import normalizar, terminos

    objetos = set()
    patron = r"\b[A-Za-z][A-Za-z0-9]*(?:[-_][A-Za-z0-9]+)+\b|\b[A-Z][A-Za-z]*(?:[ _-]+[A-Z][A-Za-z]*)?[ _-]*\d+[A-Za-z]?\b|\b[A-Za-z]+\d+[A-Za-z]*\b"
    for consulta in consultas:
        objetos.update(" ".join(terminos(m.group())) for m in re.finditer(patron, consulta) if re.search(r"\d", m.group()))
    # Una forma compuesta contiene a veces otra más corta; conserva la completa.
    return {o for o in objetos if not any(o != otro and re.search(rf"\b{re.escape(o)}\b", otro) for otro in objetos)}


def _anclas(consultas, opciones, terminos, tema=""):
    objetos = objetos_consulta(consultas)
    tokens_objeto = {t for o in objetos for t in o.split()}
    declaradas = set(terminos(tema)) - GENERICOS - tokens_objeto
    if declaradas:
        return declaradas
    formulaciones = [set(terminos(q)) - GENERICOS - tokens_objeto for q in consultas[:2]]
    comunes = set.intersection(*formulaciones) if len(formulaciones) > 1 else set()
    if not comunes:
        return set()
    frecuencia = Counter(t for u in opciones for t in set(terminos(u["texto"])))
    # Elige el término compartido más informativo de las reformulaciones.
    # No presupone si la propiedad es metalicidad, temperatura u otra.
    presentes = [t for t in comunes if frecuencia[t]]
    if not presentes:
        return set()
    mejor = max(math.log(1 + len(opciones) / frecuencia[t]) for t in presentes)
    return {t for t in presentes if math.log(1 + len(opciones) / frecuencia[t]) >= mejor * .9}


def filtrar_propiedad(opciones, consultas, tema=""):
    """El objeto delimita la fuente; la propiedad delimita lo que puede apoyar el pasaje."""
    from servicio.recuperacion import terminos, normalizar, claves_consulta

    anclas = _anclas(consultas, opciones, terminos, tema)
    if not anclas:
        return opciones
    objetos = objetos_consulta(consultas)
    pertinentes = []
    for u in opciones:
        apartado = u.get("seccion_titulo", "") or " ".join(s.get("titulo", "") for s in u.get("secciones", []))
        alcance = normalizar(" ".join([u.get("titulo", ""), apartado, u["texto"]]))
        patrones = [r"\b" + r"\s*".join(re.escape(c) for c in o.replace(" ", "")) + r"\b" for o in objetos]
        mismo_objeto = not objetos or any(re.search(p, alcance) for p in patrones)
        propiedad = claves_consulta(u["texto"] + " " + apartado, u.get("siglas", {}))
        if mismo_objeto and propiedad & anclas:
            pertinentes.append(u)
    return pertinentes


def _ventana(unidad, anclas, aspecto, terminos):
    texto = unidad["texto"]
    mejor = None
    frases = _frases(texto)
    for n, frase in enumerate(frases):
        limpio = re.sub(r"https?://[^\s)]+", "", frase.group())
        palabras = set(terminos(limpio))
        tema = len(palabras & anclas)
        if not tema:
            continue
        funcion = max((peso for patron, peso in ASPECTOS[aspecto] if re.search(patron, limpio.lower())), default=0)
        if not funcion:
            continue
        if aspecto == "incertidumbres" and not _error_de_la_propiedad(limpio, anclas):
            continue
        # Conserva la frase y su continuación literal, sin mezclar otros apartados.
        inicio = frase.start()
        fin = frases[min(n + 1, len(frases) - 1)].end()
        foco = texto[inicio:fin].strip()
        diversidad = 2 * bool(palabras & {"different", "various", "alternative", "distinct", "diferentes", "distintas"})
        diversidad += bool(palabras & {"comparison", "compare", "versus", "comparar"})
        puntos = (min(funcion, 8), diversidad, tema)
        if mejor is None or puntos > mejor[0]:
            mejor = puntos, foco
    return mejor


def _error_de_la_propiedad(texto, anclas):
    """Distingue un error de la propiedad de su efecto sobre otro resultado."""
    from servicio.recuperacion import normalizar

    tema = "(?:" + "|".join(re.escape(a) for a in sorted(anclas)) + ")"
    enlace = (r"(?:the|a|an|of|in|on|for|to|with|has|have|is|are|was|were|mean|internal|"
              r"systematic|statistical|intrinsic|random|measurement|determination|estimate|value|"
              r"determined|estimated|derived|obtained|reported|calculated)")
    error = r"(?:uncertain\w*|error\w*|precision|accuracy|incertid\w*)"
    normal = normalizar(texto)
    return bool(re.search(rf"\b{tema}\s+(?:{enlace}\s+){{0,6}}{error}\b", normal) or
                re.search(rf"\b{error}\s+(?:{enlace}\s+){{0,6}}{tema}\b", normal))


def _foco_tema(unidad, anclas, terminos):
    frases = _frases(unidad["texto"])
    coincidencias = [(len(set(terminos(f.group())) & anclas), n) for n, f in enumerate(frases)]
    if not coincidencias:
        return None
    puntos, n = max(coincidencias, key=lambda x: (x[0], -x[1]))
    if not puntos:
        return None
    return unidad["texto"][frases[n].start():frases[min(n + 1, len(frases) - 1)].end()].strip()


def priorizar(opciones, consultas, necesidades, scores, limite, tema=""):
    """Devuelve None cuando corresponde conservar la ruta anterior."""
    from servicio.recuperacion import terminos, normalizar

    if limite < 3 or not necesidades:
        return None
    # La enumeración de no detecciones conserva su selección de casos y límites.
    if any(re.search(r"\b(?:absence|without|undetected|nondetection|non detection|no detection|"
                     r"lack of evidence|weak evidence|ausencia|sin deteccion)\b", normalizar(n)) for n in necesidades):
        return None
    if not any(re.search(r"\b(?:compar|method|calibr|uncertain|limit|error|systematic|metod|incertid)\w*", n.lower())
               for n in necesidades):
        return None
    anclas = _anclas(consultas, opciones, terminos, tema)
    if not anclas:
        return None
    from servicio.resultados_comparacion import elegir
    resultado = elegir(opciones, anclas, scores)
    elegidas = [resultado] if resultado is not None else []
    # Deja al menos dos sitios al ranking general y respeta el cupo de la fuente.
    for aspecto in ASPECTOS:
        if len(elegidas) >= min(3, limite - 2):
            break
        candidatos = []
        for u in opciones:
            titulo = re.sub(r"^\s*\d+(?:\.\d+)*\s*", "", u.get("seccion_titulo", "")).lower()
            preliminar = titulo.startswith(("introduction", "introducción", "introduccion", "abstract", "resumen", "references"))
            if u.get("es_tabla") or preliminar or u.get("seccion_tipo") in {"bibliografia", "introduccion", "resumen"} or u in elegidas:
                continue
            ventana = _ventana(u, anclas, aspecto, terminos)
            if ventana:
                candidatos.append((ventana[0], scores[u["id"]], -u["ordinal"], u, ventana[1]))
        if not candidatos:
            continue
        _, _, _, u, foco = max(candidatos, key=lambda c: c[:3])
        u["foco"] = foco
        u["aspecto_comparacion"] = aspecto
        elegidas.append(u)
    if elegidas:
        for u in opciones:
            if not u.get("es_tabla") and u not in elegidas:
                foco = _foco_tema(u, anclas, terminos)
                if foco:
                    u["foco"] = foco
    return elegidas or None
