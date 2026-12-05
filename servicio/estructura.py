"""Lee la estructura del Markdown sin consultar un modelo ni cambiar el texto."""

import ast
import hashlib
import re
import unicodedata

VERSION = "markdown-v1"


def normalizar(texto):
    texto = "".join(c for c in unicodedata.normalize("NFD", texto.casefold())
                    if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def tipo_seccion(titulo):
    t = normalizar(titulo)
    if re.fullmatch(r"(?:\d+ )?(?:references|bibliography|bibliografia|referencias(?: bibliograficas)?)", t):
        return "bibliografia"
    if any(p in t for p in ("conclusion", "conclusiones")):
        return "conclusiones"
    if t in {"abstract", "resumen"}:
        return "resumen"
    if any(p in t for p in ("method", "metodo", "observation", "observacion", "data reduction", "analysis", "analisis")):
        return "metodos"
    if any(p in t for p in ("result", "resultado", "discussion", "discusion")):
        return "resultados"
    return "otra"


def metadatos(texto):
    cabecera = re.match(r"^\ufeff?---\s*\n(.*?)\n---(?:\s*\n|$)", texto, re.S)
    campos = dict(re.findall(r"^(title|authors|doi|year|data_rows|columns):\s*([^\n]+)$",
                             cabecera.group(1), re.M)) if cabecera else {}
    salida = {k: v.strip().strip('\"\'') for k, v in campos.items()}
    if "authors" in campos:
        try:
            autores = ast.literal_eval(campos["authors"])
            if isinstance(autores, list) and all(isinstance(a, str) for a in autores):
                salida["authors"] = autores
            else:
                salida.pop("authors", None)
        except (ValueError, SyntaxError):
            salida.pop("authors", None)
    return salida


def bibliografia(secciones):
    fuentes = [s for s in secciones if s["tipo"] == "bibliografia"]
    resultado = {"estado": "ausente", "cantidad": None, "entradas": [], "secciones": []}
    if not fuentes:
        return resultado
    entradas, problemas = [], []
    for s in fuentes:
        resultado["secciones"].append(s["id"])
        actual = None
        for numero, linea in enumerate(s["texto"].splitlines(), s["linea_inicio"] + 1):
            if not linea.strip():
                continue
            inicio = re.match(r"^\s{0,3}(?:[-+*]\s+|\[\d+\]\s+|\d+[.)]\s+)(\S.*)$", linea)
            if inicio:
                actual = {"texto": inicio.group(1), "linea_inicio": numero, "linea_fin": numero}
                entradas.append(actual)
            elif actual is not None:
                actual["texto"] += "\n" + linea.rstrip()
                actual["linea_fin"] = numero
            else:
                problemas.append("La bibliografía no tiene entradas delimitadas por viñetas o números.")
        if re.search(r"\[\s*\.\.\.\s*\]|\[incomplet[oa]\]|bibliograf[ií]a incompleta|references omitted", s["texto"], re.I):
            problemas.append("El archivo declara una bibliografía incompleta.")
    if not entradas:
        problemas.append("No se identificaron entradas bibliográficas.")
    resultado.update(estado="revisar" if problemas else "identificada",
                     cantidad=None if problemas else len(entradas), entradas=entradas)
    if problemas:
        resultado["motivo"] = " ".join(dict.fromkeys(problemas))
    return resultado


def celdas(linea):
    return [v.strip() for v in re.split(r"(?<!\\)\|", linea.strip().strip("|"))]


def leer(texto):
    lineas = texto.splitlines()
    inicio = 0
    if lineas and lineas[0].lstrip("\ufeff").strip() == "---":
        inicio = next((n + 1 for n in range(1, len(lineas)) if lineas[n].strip() == "---"), 0)
    encabezados, fuera_codigo = [], []
    cerca = None
    for n, linea in enumerate(lineas):
        marca = re.match(r"^\s{0,3}(`{3,}|~{3,})", linea)
        if marca:
            if cerca is None:
                cerca = marca.group(1)
            elif marca.group(1)[0] == cerca[0] and len(marca.group(1)) >= len(cerca):
                cerca = None
            fuera_codigo.append(False)
            continue
        activo = cerca is None and n >= inicio
        fuera_codigo.append(activo)
        if activo:
            h = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)(?:\s+#+)?\s*$", linea)
            if h:
                encabezados.append((n, len(h.group(1)), h.group(2)))
    secciones, pila = [], []
    if not encabezados or encabezados[0][0] > inicio:
        encabezados.insert(0, (inicio - 1, 0, "Documento"))
    for pos, (n, nivel, titulo) in enumerate(encabezados):
        fin = encabezados[pos + 1][0] if pos + 1 < len(encabezados) else len(lineas)
        while pila and pila[-1][0] >= nivel:
            pila.pop()
        ruta = [t for _, t in pila] + [titulo]
        pila.append((nivel, titulo))
        secciones.append({"id": f"s{pos + 1}", "titulo": titulo, "ruta": ruta,
                          "nivel": nivel, "tipo": tipo_seccion(titulo),
                          "linea_inicio": max(1, n + 1), "linea_fin": fin,
                          "texto": "\n".join(lineas[n + 1:fin])})
    tablas, n = [], inicio
    while n + 1 < len(lineas):
        columnas = celdas(lineas[n])
        separador = celdas(lineas[n + 1])
        if (fuera_codigo[n] and "|" in lineas[n] and len(columnas) >= 2
                and len(separador) == len(columnas)
                and all(re.fullmatch(r":?-{3,}:?", v) for v in separador)):
            comienzo = n
            n += 2
            filas = []
            while n < len(lineas) and fuera_codigo[n] and "|" in lineas[n] and lineas[n].strip():
                filas.append(celdas(lineas[n]))
                n += 1
            seccion = next(s for s in reversed(secciones) if s["linea_inicio"] <= comienzo + 1)
            tablas.append({"id": f"t{len(tablas) + 1}", "seccion": seccion["id"],
                           "titulo": seccion["titulo"], "columnas": columnas, "filas": filas,
                           "linea_inicio": comienzo + 1, "linea_fin": n,
                           "estado": "identificada" if all(len(f) == len(columnas) for f in filas) else "revisar",
                           "texto": "\n".join(lineas[comienzo:n])})
        else:
            n += 1
    return {"version": VERSION, "sha256_texto": hashlib.sha256(texto.encode()).hexdigest(),
            "metadatos": metadatos(texto), "secciones": secciones, "tablas": tablas,
            "bibliografia": bibliografia(secciones)}


def seleccionar_secciones(estructura, solicitadas):
    if not solicitadas:
        return estructura["secciones"]
    seleccion = []
    for s in estructura["secciones"]:
        for pedido in solicitadas:
            p = normalizar(pedido)
            if p and (p == s["tipo"] or p in normalizar(s["titulo"])):
                seleccion.append(s)
                break
    return seleccion


def expandir_secciones(estructura, seleccion):
    """Una lectura del apartado padre incluye sus subapartados, sin duplicarlos."""
    ids = {s["id"] for s in seleccion}
    salida, cubiertas = [], set()
    todas = estructura["secciones"]
    for n, s in enumerate(todas):
        if s["id"] not in ids or s["id"] in cubiertas:
            continue
        copia = dict(s)
        partes = [s["texto"]]
        for hija in todas[n + 1:]:
            if hija["nivel"] <= s["nivel"]:
                break
            partes.append("#" * hija["nivel"] + " " + hija["titulo"] + "\n" + hija["texto"])
            copia["linea_fin"] = hija["linea_fin"]
            cubiertas.add(hija["id"])
        copia["texto"] = "\n\n".join(partes)
        salida.append(copia)
    return salida


def ubicaciones(texto, secciones):
    """Conserva varias secciones si un fragmento cruza una frontera."""
    candidatos = [l.strip() for l in texto.splitlines() if len(l.strip()) >= 35 and not l.startswith("#")]
    encontrados = [s for s in secciones if any(l in s["texto"] for l in candidatos[:3])]
    return [{k: s[k] for k in ("id", "titulo", "ruta", "tipo", "linea_inicio", "linea_fin")} for s in encontrados]
