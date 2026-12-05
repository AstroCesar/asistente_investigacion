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


def extraer_siglas(texto):
    """Acepta definiciones explícitas y descarta siglas con sentidos incompatibles."""
    texto = texto.replace(r"\[", "[").replace(r"\]", "]")
    sentidos = {}
    for m in re.finditer(r"[\[(]([A-Z][A-Z0-9-]{1,7}s?)[\])]", texto):
        corta = m.group(1).removesuffix("s")
        letras = [c.casefold() for c in corta if c.isalpha()]
        if len(letras) < 2:
            continue
        previa = texto[max(0, m.start() - 200):m.start()].strip()
        palabras = list(re.finditer(r"\S+", previa))[-max(len(letras) * 2, len(letras) + 5):]
        if not palabras:
            continue
        larga = previa[palabras[0].start():]
        cursor, comienzo = len(larga) - 1, None
        for n in range(len(letras) - 1, -1, -1):
            while cursor >= 0 and (larga[cursor].casefold() != letras[n] or
                    (n == 0 and cursor > 0 and larga[cursor - 1].isalnum())):
                cursor -= 1
            if cursor < 0:
                break
            comienzo = cursor
            cursor -= 1
        else:
            expansion = normalizar(larga[comienzo:])
            if 2 <= len(expansion.split()) <= len(letras) + 5:
                sentidos.setdefault(corta.casefold(), set()).add(expansion)
    return {sigla: next(iter(definiciones)) for sigla, definiciones in sentidos.items() if len(definiciones) == 1}


def claves_consulta(consulta, siglas):
    palabras = normalizar(consulta).split()
    claves = set(terminos(consulta))
    for sigla, expansion in siglas.items():
        frase = expansion.split()
        coincide = any(all(a == b or (len(b) > 3 and (a == b + "s" or b == a + "s"))
                            for a, b in zip(palabras[i:i + len(frase)], frase))
                       for i in range(len(palabras) - len(frase) + 1))
        variantes = {sigla, sigla + "s"}
        if coincide or variantes.intersection(palabras):
            claves.update(variantes)
            claves.update(terminos(expansion))
    return claves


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


def anotar_secciones(unidades, estructura):
    """Identifica el apartado principal sin cambiar fragmentos ni vectores."""
    if not estructura:
        return unidades
    if "siglas" not in estructura:
        estructura["siglas"] = extraer_siglas("\n\n".join(s["texto"] for s in estructura["secciones"]))
    por_id = {s["id"]: s for s in estructura["secciones"]}
    mapa = estructura.get("fragmentos", [])
    for u in unidades:
        u["siglas"] = estructura["siglas"]
        if u["es_tabla"]:
            encabezados = set(re.findall(r"^#{1,6}\s+(.+?)\s*$", u["texto"], re.M))
            u["secciones_contenidas"] = [s["id"] for s in estructura["secciones"] if s["titulo"] in encabezados]
            continue
        if u["ordinal"] >= len(mapa):
            continue
        candidatos = [por_id[s["id"]] for s in mapa[u["ordinal"]] if s["id"] in por_id]
        lineas = [l.strip() for l in u["texto"].splitlines() if len(l.strip()) >= 35 and not l.startswith("#")]
        encabezados = set(re.findall(r"^#{1,6}\s+(.+?)\s*$", u["texto"], re.M))
        if not candidatos:
            candidatos = [s for s in estructura["secciones"]
                          if s["titulo"] in encabezados or any(l in s["texto"] for l in lineas)]
        if not candidatos and len(estructura["secciones"]) == 1:
            s = estructura["secciones"][0]
            if u["texto"].strip() and u["texto"].strip() in s["texto"]:
                candidatos = [s]
        if not candidatos:
            continue
        principal = max(candidatos, key=lambda s: sum(len(l) for l in lineas if l in s["texto"]))
        u.update(seccion=principal["id"], seccion_titulo=principal["titulo"], seccion_tipo=principal["tipo"])
        u["secciones_contenidas"] = [s["id"] for s in candidatos]
    return unidades


def seleccionar_diverso(orden, limite, prioritarios=()):
    """Reserva primero apartados distintos; evita gastar un sitio en el vecino ya incluido."""
    seleccion, secciones, textos = [], set(), set()

    def disponible(u):
        texto = " ".join(u["texto"].split())
        if texto in textos:
            return False
        # El contexto añade el vecino siguiente de cada pasaje de prosa.
        return not any(not u.get("es_tabla", u.get("tabla_completa", False))
                       and not v.get("es_tabla", v.get("tabla_completa", False))
                       and u["ordinal"] == v["ordinal"] + 1 for v in seleccion)

    def agregar(u):
        seleccion.append(u)
        textos.add(" ".join(u["texto"].split()))
        apartado = u.get("grupo_contexto", u.get("seccion"))
        if apartado:
            secciones.add(apartado)

    for u in prioritarios:
        if len(seleccion) >= limite:
            break
        if u not in seleccion and disponible(u):
            agregar(u)

    for repetir_apartado in (False, True):
        for u in orden:
            if len(seleccion) >= limite:
                return seleccion
            if u in seleccion or not disponible(u):
                continue
            apartado = u.get("grupo_contexto", u.get("seccion"))
            if not repetir_apartado and apartado and apartado in secciones:
                continue
            agregar(u)
    return seleccion


def identificadores(texto):
    """Nombres alfanuméricos escritos en el pasaje; no contiene un catálogo de objetos."""
    omitir = {"figure", "fig", "table", "tabla", "section", "seccion", "equation", "eq", "s", "p"}
    texto = re.sub(r"https?://[^\s)]+", "", texto)
    encontrados = re.findall(r"\b[A-Z][A-Za-z]{0,14}(?:[ _-]+[A-Z][a-z]{1,14})?[ _-]*\d{1,5}[A-Za-z]?\b", texto)
    return list(dict.fromkeys(normalizar(n) for n in encontrados
                             if normalizar(n).split()[0] not in omitir))


CALIFICADORES = set("weak evidence non detection detections absence lack reasons reason distinction between observational limits limit limited limitations limitation sample size few small only why cause causes or no not without except none possible possibly debil evidencia ausencia deteccion razones motivos limites limitaciones muestra porque sin excepto ninguna ningun".split())
NEGACION = {"without", "except", "neither", "absence", "lack", "undetected", "nondetection", "sin", "excepto", "ausencia"}
BUSCAR_AUSENCIA = NEGACION | {"weak", "non", "no", "not", "none", "limited", "limitations", "limits", "debil", "limitaciones"}


def ventana_evidencia(unidad, necesidad, contexto=""):
    """Relaciona la ausencia con su tema en una frase, no en todo el fragmento."""
    if not set(terminos(necesidad)) & BUSCAR_AUSENCIA:
        return 0, unidad["texto"]
    siglas = unidad.get("siglas", {})
    tema = claves_consulta(necesidad, siglas) - CALIFICADORES
    if not tema:
        tema = claves_consulta(contexto, siglas) - CALIFICADORES
    mejor = (0, unidad["texto"])
    for frase in re.split(r"(?<=[.!?])\s+|\n\s*\n", unidad["texto"]):
        palabras = set(terminos(frase))
        for sigla, expansion in siglas.items():
            if {sigla, sigla + "s"} & palabras:
                palabras.update(terminos(expansion))
        coincidencias = len(tema & palabras)
        fuerza = 2 if palabras & NEGACION else 1 if palabras & {"no", "not", "none", "never", "nunca"} else 0
        puntos = fuerza * coincidencias
        if puntos > mejor[0]:
            mejor = (puntos, frase)
    return mejor


def cubrir_necesidades(opciones, necesidades, rankings, limite, contexto=""):
    """Reserva evidencia de cada parte y contexto del mismo objeto en la misma fuente."""
    if not necesidades or limite < 2:
        return []
    grupos, focos = [], {}
    ids = {u["id"] for u in opciones}
    for necesidad in necesidades:
        lexical = puntuar_palabras(opciones, [necesidad])
        semantico = Counter()
        locales = [[i for i in dict.fromkeys(r) if i in ids] for r in rankings.get(necesidad, [])]
        locales = [r for r in locales if r]
        for r in locales:
            for puesto, id_ in enumerate(r, 1):
                semantico[id_] += 1 / ((60 + puesto) * len(locales))
        por_palabras = sorted(opciones, key=lambda u: (-lexical[u["id"]], u["ordinal"]))
        for puesto, u in enumerate(por_palabras, 1):
            if lexical[u["id"]] > 0:
                semantico[u["id"]] += 2 / (60 + puesto)
        evidencia = {u["id"]: ventana_evidencia(u, necesidad, contexto) for u in opciones}
        for id_, (puntos, frase) in evidencia.items():
            if puntos > focos.get(id_, (0, ""))[0]:
                focos[id_] = (puntos, frase)
        for u in opciones:
            if u["id"] in focos:
                u["foco"] = focos[u["id"]][1]
        grupos.append(sorted((u for u in opciones if semantico[u["id"]] > 0),
                             key=lambda u: (-evidencia[u["id"]][0], -semantico[u["id"]], -lexical[u["id"]], u["ordinal"])))
    iniciales = []
    reserva = max(1, limite - 2)
    for posicion in range(2):
        for grupo in grupos:
            candidato = next((u for u in grupo if u not in iniciales), None)
            if candidato and len(iniciales) < reserva:
                iniciales.append(candidato)
    ampliaciones = []
    for u in iniciales:
        if u.get("es_tabla") or u.get("seccion_tipo") == "bibliografia":
            continue
        for nombre in identificadores(focos.get(u["id"], (0, u["texto"]))[1]):
            candidatos = [v for v in opciones if v not in iniciales and v not in ampliaciones
                          and not v.get("es_tabla") and v.get("seccion_tipo") != "bibliografia"
                          and re.search(rf"\b{re.escape(nombre)}\b", normalizar(v["texto"]))]
            if not candidatos:
                continue
            puntos = puntuar_palabras(candidatos, [nombre + " " + " ".join(necesidades) +
                                                 " sample size members measurements uncertainty limits"])
            def contexto_identificador(v):
                frases = re.split(r"(?<=[.!?])\s+|\n\s*\n", v["texto"])
                for n, frase in enumerate(frases):
                    if re.search(rf"\b{re.escape(nombre)}\b", normalizar(frase)):
                        return " ".join(frases[n:n + 2])
                return ""
            def calidad(v):
                cerca = contexto_identificador(v)
                palabras = set(terminos(cerca))
                limites = len(palabras & {"only", "few", "small", "limited", "uncertain", "insufficient",
                                         "uncertainty", "errors", "unreliable", "pocos", "solo", "limitada"})
                muestra_reducida = bool(re.search(
                    r"\b(?:only|just|few|small|limited|insufficient|pocos|solo)\b(?:\s+\w+){0,4}\s+"
                    r"(?:samples?|members?|measurements?|observations?|stars?|patients?|participants?|"
                    r"trials?|readings?|events?|replicates?|mediciones|muestras|miembros)\b",
                    normalizar(cerca)))
                return (muestra_reducida, limites, puntos[v["id"]], -v["ordinal"])
            elegido = max(candidatos, key=calidad)
            elegido["foco"] = contexto_identificador(elegido)
            ampliaciones.append(elegido)
            if len(ampliaciones) >= min(2, limite - len(iniciales)):
                return iniciales + ampliaciones
    return iniciales + ampliaciones


def puntuar_palabras(unidades, consultas):
    bolsas = [Counter(terminos(u["texto"])) for u in unidades]
    frecuencias = Counter(t for bolsa in bolsas for t in bolsa)
    promedio = sum(sum(b.values()) for b in bolsas) / max(1, len(bolsas))
    pregunta = " ".join(consultas)
    claves_por_doc = {}
    # Conserva como una frase los identificadores, por ejemplo Ton_2 / Ton 2.
    nombres = [n for n in re.findall(r"\b[a-z]+\s+\d+\b", normalizar(pregunta))
               if n.split()[0] not in OMITIR]
    puntuaciones = {}
    for u, bolsa in zip(unidades, bolsas):
        doc = u["documento_id"]
        if doc not in claves_por_doc:
            claves_por_doc[doc] = claves_consulta(pregunta, u.get("siglas", {}))
        claves = claves_por_doc[doc]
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


def presupuestos(documentos, limite_por_fuente, prioridades=()):
    """Redistribuye los mismos sitios; ninguna fuente candidata queda sin uno."""
    docs = sorted(documentos)
    if not docs:
        return {}
    total = len(docs) * limite_por_fuente
    pesos = {doc: 4 if doc in prioridades else 1 for doc in docs}
    suma = sum(pesos.values())
    partes = {doc: max(1, total * pesos[doc] // suma) for doc in docs}
    # El mínimo de un sitio por fuente puede exceder el total con cupos
    # pequeños. Retira el exceso de los cupos mayores, sin borrar fuentes.
    while sum(partes.values()) > total:
        mayor = max(docs, key=lambda doc: (partes[doc], pesos[doc], doc))
        partes[mayor] -= 1
    orden = sorted(docs, key=lambda doc: (-(total * pesos[doc] % suma), -pesos[doc], doc))
    while sum(partes.values()) < total:
        for doc in orden:
            if sum(partes.values()) == total:
                break
            partes[doc] += 1
    return partes


def combinar(unidades, rankings, consultas, objetivo="pasaje", limite_por_fuente=5, tablas_preferidas=None,
             secciones_cubiertas=None, prioridades=(), necesidades=(), rankings_necesidades=None,
             comparacion_por_aspectos=False, tema=""):
    """Mezcla rankings y reserva espacio para cada documento solicitado."""
    lexical = puntuar_palabras(unidades, consultas)
    por_doc = {}
    for u in unidades:
        por_doc.setdefault(u["documento_id"], []).append(u)
    cupos = presupuestos(por_doc, limite_por_fuente, prioridades)
    elegidas = []
    for doc, opciones in por_doc.items():
        if secciones_cubiertas:
            cubiertas = secciones_cubiertas.get(doc, set())
            pendientes = []
            for u in opciones:
                apartados = set(u.get("secciones_contenidas", [u["seccion"]] if u.get("seccion") else []))
                nuevas = apartados - cubiertas
                if apartados and not nuevas:
                    continue
                if nuevas:
                    u["grupo_contexto"] = u.get("seccion") if u.get("seccion") in nuevas else sorted(nuevas)[0]
                pendientes.append(u)
            opciones = pendientes
        if comparacion_por_aspectos and objetivo == "comparacion":
            from servicio.comparacion import filtrar_propiedad
            opciones = filtrar_propiedad(opciones, consultas, tema)
        if objetivo == "lista" and tablas_preferidas is not None:
            opciones = [u for u in opciones if not u.get("tabla_completa") or u["id"] in tablas_preferidas]
        ids = {u["id"] for u in opciones}
        scores = Counter()
        locales_por_consulta = [[i for i in dict.fromkeys(ranking) if i in ids] for ranking in rankings]
        locales_por_consulta = [locales for locales in locales_por_consulta if locales]
        for locales in locales_por_consulta:
            for posicion, id_ in enumerate(locales, 1):
                # Las reformulaciones no multiplican el peso de un canal entero.
                scores[id_] += 1 / ((60 + posicion) * len(locales_por_consulta))
        scores_semanticos = scores.copy()
        orden_palabras = sorted(opciones, key=lambda u: (-lexical[u["id"]], u["ordinal"]))
        for posicion, u in enumerate(orden_palabras, 1):
            if lexical[u["id"]] > 0:
                scores[u["id"]] += 2 / (60 + posicion)
        orden = sorted(opciones, key=lambda u: (-scores[u["id"]], -lexical[u["id"]], u["ordinal"]))
        if objetivo == "lista":
            tablas = [u for u in orden_palabras if u.get("tabla_completa") and
                      (u["id"] in tablas_preferidas if tablas_preferidas is not None else lexical[u["id"]] > 0)]
            orden = tablas[:2] + [u for u in orden if u not in tablas[:2]]
        prioritarios = None
        if comparacion_por_aspectos and objetivo == "comparacion":
            from servicio.comparacion import priorizar
            prioritarios = priorizar(opciones, consultas, necesidades, scores_semanticos, cupos[doc], tema)
        if prioritarios is None:
            prioritarios = cubrir_necesidades(opciones, necesidades, rankings_necesidades or {}, cupos[doc],
                                             consultas[0] if consultas else "")
        elegidas.append(seleccionar_diverso(orden, cupos[doc], prioritarios))
    # Intercala fuentes: una fuente no puede ocupar todo el contexto.
    return [grupo[n] for n in range(max(cupos.values(), default=0)) for grupo in elegidas if n < len(grupo)]
