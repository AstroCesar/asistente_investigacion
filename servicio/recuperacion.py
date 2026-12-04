"""Combina significado, palabras e identificadores sin recalcular el índice."""

import math
import re
import unicodedata
from collections import Counter
from pathlib import Path


def normalizar(texto):
    texto = "".join(c for c in unicodedata.normalize("NFD", texto.casefold()) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"([a-z])(\d)", r"\1 \2", texto)).strip()


OMITIR = set("de del la el los las un una unos unas en y o que cual cuales como para por con segun sus su al a the of and in on for from what which how is are study paper articulo trabajo fuente source cargados cargadas datos dato valor valores results result survey".split())


def terminos(texto):
    return [t for t in normalizar(texto).split() if t not in OMITIR]


def elegir_fuentes(pregunta, documentos, propuestas=(), exclusivo=False):
    """Las menciones de archivos y años se suman: una no borra a las otras."""
    pregunta_normal = normalizar(pregunta)
    anios = set(re.findall(r"\b(?:19|20)\d{2}\b", pregunta))
    por_nombre = {d["documento_id"] for d in documentos
                  if re.search(rf"\b{re.escape(normalizar(Path(d['fuente']).stem))}\b", pregunta_normal)}
    por_anio = {d["documento_id"] for d in documentos if d.get("anio") in anios}
    explicitas = por_nombre | por_anio
    # Un plan del modelo puede omitir una fuente o inventar una restricción.
    # Sin una mención del usuario que delimite documentos, busca en el catálogo
    # completo. El generador decide qué pasajes contestan la pregunta.
    if not explicitas:
        return {d["documento_id"] for d in documentos}
    propuestas = set(propuestas)
    elegidas = {d["documento_id"] for d in documentos if d["fuente"] in propuestas}
    # «Los resultados que aparecen solo en X» no restringe una comparación entera.
    exclusivo = exclusivo or bool(re.search(
        r"^(?:(?:usando|utilizando|usa|consulta|segun)\s+)?(?:solo|solamente|unicamente|exclusivamente)\b",
        pregunta_normal))
    if exclusivo:
        return explicitas or elegidas or {d["documento_id"] for d in documentos}
    return explicitas | elegidas or {d["documento_id"] for d in documentos}


def unidades_documento(doc, trozos, reunir_tabla):
    unidades, por_texto, por_ordinal = [], {}, {}
    for ordinal, texto in sorted(trozos.items()):
        tabla = reunir_tabla(ordinal, trozos)
        cuerpo = tabla["texto"] if tabla else texto
        if cuerpo not in por_texto:
            u = {"id": f"{doc['documento_id']}:{ordinal}", "documento_id": doc["documento_id"],
                 "fuente": doc["fuente"], "titulo": doc["titulo"], "texto": cuerpo,
                 "ordinal": ordinal, "es_tabla": any(l.startswith("|") for l in cuerpo.splitlines())}
            if tabla:
                u["tabla_completa"] = tabla["tabla_completa"]
            elif u["es_tabla"]:
                u["tabla_completa"] = False
            por_texto[cuerpo] = u
            unidades.append(u)
        por_ordinal[ordinal] = por_texto[cuerpo]["id"]
    return unidades, por_ordinal


def puntuar_palabras(unidades, consultas):
    bolsas = [Counter(terminos(u["texto"])) for u in unidades]
    frecuencias = Counter(t for bolsa in bolsas for t in bolsa)
    promedio = sum(sum(b.values()) for b in bolsas) / max(1, len(bolsas))
    pregunta = " ".join(consultas)
    claves = set(terminos(pregunta))
    # Conserva como una frase los identificadores, por ejemplo Ton_2 / Ton 2.
    nombres = [n for n in re.findall(r"\b[a-z]+\s+\d+\b", normalizar(pregunta))
               if n.split()[0] not in OMITIR]
    puntuaciones = {}
    for u, bolsa in zip(unidades, bolsas):
        largo = sum(bolsa.values())
        puntos = 0.0
        for t in claves & bolsa.keys():
            idf = math.log(1 + (len(bolsas) - frecuencias[t] + .5) / (frecuencias[t] + .5))
            f = bolsa[t]
            puntos += idf * f * 2.2 / (f + 1.2 * (.25 + .75 * largo / max(1, promedio)))
        normal = normalizar(u["texto"])
        puntos += 4 * sum(bool(re.search(rf"\b{re.escape(n)}\b", normal)) for n in nombres)
        puntuaciones[u["id"]] = puntos
    return puntuaciones


def combinar(unidades, rankings, consultas, objetivo="pasaje", limite_por_fuente=5, tablas_preferidas=None):
    """Mezcla rankings y reserva espacio para cada documento solicitado."""
    lexical = puntuar_palabras(unidades, consultas)
    por_doc = {}
    for u in unidades:
        por_doc.setdefault(u["documento_id"], []).append(u)
    elegidas = []
    for doc, opciones in por_doc.items():
        if objetivo == "lista" and tablas_preferidas is not None:
            opciones = [u for u in opciones if not u.get("tabla_completa") or u["id"] in tablas_preferidas]
        ids = {u["id"] for u in opciones}
        scores = Counter()
        for ranking in rankings:
            locales = [i for i in dict.fromkeys(ranking) if i in ids]
            for posicion, id_ in enumerate(locales, 1):
                scores[id_] += 1 / (60 + posicion)
        orden_palabras = sorted(opciones, key=lambda u: (-lexical[u["id"]], u["ordinal"]))
        for posicion, u in enumerate(orden_palabras, 1):
            if lexical[u["id"]] > 0:
                scores[u["id"]] += 2 / (60 + posicion)
        orden = sorted(opciones, key=lambda u: (-scores[u["id"]], -lexical[u["id"]], u["ordinal"]))
        if objetivo == "lista":
            tablas = [u for u in orden_palabras if u.get("tabla_completa") and
                      (u["id"] in tablas_preferidas if tablas_preferidas is not None else lexical[u["id"]] > 0)]
            orden = tablas[:2] + [u for u in orden if u not in tablas[:2]]
        elegidas.append(orden[:limite_por_fuente])
    # Intercala fuentes: una fuente no puede ocupar todo el contexto.
    return [grupo[n] for n in range(limite_por_fuente) for grupo in elegidas if n < len(grupo)]
