"""Recupera párrafos literales de la misma fuente, versión y apartado."""

import re


def _texto_modelo(fragmento):
    foco = " ".join(fragmento.get("foco", "").split())
    original = " ".join(fragmento["texto"].split())
    return foco if foco and foco in original else fragmento["texto"]


def _semilla(fragmento):
    semilla = fragmento.get("semilla_parrafo", "")
    if semilla and " ".join(semilla.split()) in " ".join(fragmento["texto"].split()):
        return semilla
    return _texto_modelo(fragmento)


def _buscar_parrafo(fragmento, organizada, limite, propiedad):
    if (not organizada or not fragmento.get("version_documento")
            or organizada.get("huella") != fragmento.get("version_documento")
            or fragmento.get("tabla_completa") is not None
            or any(l.lstrip().startswith("|") for l in fragmento["texto"].splitlines())):
        return None
    semilla = _semilla(fragmento).strip()
    # El fragmentador conserva encabezados; el cuerpo del apartado no los repite.
    semilla = re.sub(r"^[ \t]{0,3}#{1,6}[ \t]+[^\n]*$", "", semilla, flags=re.M).strip()
    if len(semilla) < 30:
        return None
    patron = re.compile(r"\s+".join(re.escape(p) for p in semilla.split()))
    ids = {s["id"] for s in fragmento.get("secciones", [])}
    coincidencias = []
    for seccion in organizada["secciones"]:
        if ids and seccion["id"] not in ids:
            continue
        if seccion.get("tipo") in {"bibliografia", "resumen"}:
            continue
        if propiedad is not None:
            from servicio.recuperacion import terminos
            anclas = set(terminos(propiedad))
            encabezados = " ".join(seccion.get("ruta", [seccion["titulo"]]))
            resultado = fragmento.get("aspecto_comparacion") == "resultados"
            if not anclas or (not resultado and not anclas.intersection(terminos(encabezados))):
                continue
        texto = seccion["texto"]
        for m in patron.finditer(texto):
            bloques = [b for b in re.finditer(r"\S.*?(?=\n[ \t]*\n|\Z)", texto, re.S)
                       if b.end() > m.start() and b.start() < m.end()]
            if not bloques:
                continue
            inicio = bloques[0].start()
            fin = bloques[-1].end()
            while fin > inicio and texto[fin - 1].isspace():
                fin -= 1
            padre = texto[inicio:fin]
            if (len(padre) > limite or any(l.lstrip().startswith(("|", "```", "~~~"))
                                           for l in padre.splitlines())):
                continue
            coincidencias.append((seccion, inicio, fin, padre))
    # Una frase repetida en apartados distintos no determina su procedencia.
    return coincidencias[0] if len(coincidencias) == 1 else None


def expandir_contexto(fragmentos, estructuras, *, maximo_pasaje=6000, maximo_total=24000,
                     propiedad=None):
    """Amplía sin inventar texto ni aumentar un contexto que ya supera el presupuesto.

    estructuras usa claves (fuente, versión). Sin coincidencia inequívoca se
    conserva el fragmento anterior, incluido su foco. En comparaciones exige
    alcance explícito en el encabezado o un pasaje reservado de resultados.
    No consulta el índice.
    """
    if maximo_pasaje <= 0 or maximo_total <= 0:
        raise ValueError("Los límites del contexto deben ser positivos.")
    usados = sum(len(_texto_modelo(f)) for f in fragmentos)
    presupuesto = max(usados, maximo_total)
    salida, vistos = [], set()
    for original in fragmentos:
        f = dict(original)
        clave = (f["fuente"], f.get("version_documento", ""))
        organizada = estructuras.get(clave)
        padre = _buscar_parrafo(f, organizada, maximo_pasaje, propiedad)
        f.pop("semilla_parrafo", None)
        if padre is None:
            salida.append(f)
            continue
        seccion, inicio, fin, texto = padre
        identidad = (*clave, seccion["id"], inicio, fin)
        if identidad in vistos:
            usados -= len(_texto_modelo(f))
            continue
        nuevo_tamano = usados - len(_texto_modelo(f)) + len(texto)
        if nuevo_tamano > presupuesto:
            salida.append(f)
            continue
        f["texto"] = texto
        f.pop("foco", None)
        f["secciones"] = [{k: seccion[k] for k in
            ("id", "titulo", "ruta", "tipo", "linea_inicio", "linea_fin") if k in seccion}]
        f["contexto_parrafo"] = {"seccion": seccion["id"], "inicio": inicio, "fin": fin}
        salida.append(f)
        vistos.add(identidad)
        usados = nuevo_tamano
    for n, f in enumerate(salida, 1):
        f["numero"] = n
    return salida
