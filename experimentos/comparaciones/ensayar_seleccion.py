"""Reproduce la selección sobre trazas guardadas, sin proveedor ni embeddings."""

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import sys

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from servicio.rag import fragmentos_para_modelo
from servicio.recuperacion import combinar


def etapas(traza):
    return {x["etapa"]: x["datos"] for x in traza["etapas"]}


def reconstruir(seleccion, traza, ventanas):
    originales = etapas(traza)["contexto_original"]["fragmentos"]
    resumenes = [deepcopy(f) for f in originales if f.get("secciones") and
        all(s.get("titulo", "").strip().lower() in {"abstract", "resumen"} for s in f["secciones"])]
    resultado, cubiertos = [], set()
    for u in seleccion:
        doc, ordinal = u["documento_id"], u["ordinal"]
        if (doc, ordinal) in cubiertos:
            continue
        texto = u["texto"]
        if not u["es_tabla"]:
            vecinos = [ordinal]
            siguiente = ventanas[doc].get(str(ordinal + 1), "")
            if siguiente and (doc, ordinal + 1) not in cubiertos and not any(l.startswith("|") for l in siguiente.splitlines()):
                vecinos.append(ordinal + 1)
            texto = "\n\n".join(ventanas[doc][str(n)] for n in vecinos)
            cubiertos.update((doc, n) for n in vecinos)
        f = {"fuente": u["fuente"], "texto": texto, "titulo": u.get("titulo", ""),
             "seccion_titulo": u.get("seccion_titulo", "")}
        for campo in ("foco", "aspecto_comparacion"):
            if u.get(campo):
                f[campo] = u[campo]
        resultado.append(f)
    return fragmentos_para_modelo(resumenes + resultado)


def comparar(traza, corpus, baseline_capturada=False):
    e = etapas(traza)
    assert e["catalogo"]["versiones_activas"] == corpus["versiones_activas"], "Cambió la versión del catálogo"
    original = e["entrada_modelo"]["fragmentos"]
    reconstruido = reconstruir(e["seleccion"], traza, corpus["ventanas"])
    pares = lambda fs: [(f["fuente"], f["texto"]) for f in fs]
    assert pares(reconstruido) == pares(original), "La reproducción no coincide con el contexto real"
    d = e["recuperacion"]
    unidades = deepcopy(d["candidatos"])
    opciones = {
        "objetivo": d["objetivo"], "limite_por_fuente": max(1, min(5, 20 // len({u['documento_id'] for u in unidades}))),
        "tablas_preferidas": None if d["tablas_preferidas"] is None else set(d["tablas_preferidas"]),
        "secciones_cubiertas": {doc: set(s) for doc, s in d["secciones_cubiertas"].items()},
        "prioridades": {u["documento_id"] for u in unidades if u["fuente"] in d["propuestas"]},
        "necesidades": e["fuentes_candidatas"]["necesidades"], "rankings_necesidades": d["rankings_necesidades"],
    }
    if not baseline_capturada:
        anterior = combinar(deepcopy(unidades), d["rankings"], d["consultas"], **opciones)
        assert [u["id"] for u in anterior] == [u["id"] for u in e["seleccion"]], "El ranking anterior no se reprodujo"
    tema = e["plan"].get("tema", "")
    nueva = combinar(deepcopy(unidades), d["rankings"], d["consultas"], **opciones,
                     comparacion_por_aspectos=True, tema=tema)
    contexto = reconstruir(nueva, traza, corpus["ventanas"])
    if d["objetivo"] == "comparacion":
        from servicio.comparacion import filtrar_propiedad
        contexto = filtrar_propiedad(contexto, d["consultas"], tema)
    return {
        "traza_id": traza["id"], "pregunta": traza.get("pregunta", ""), "objetivo": d["objetivo"],
        "antes": {"seleccion": e["seleccion"], "contexto": original},
        "despues": {"seleccion": nueva, "contexto": contexto},
        "contexto_real_reproducido": True,
        "baseline_capturada": baseline_capturada,
        "mismo_control": pares(original) == pares(contexto),
        "pasajes": {"antes": len(original), "despues": len(contexto)},
        "caracteres": {"antes": sum(len(f["texto"]) for f in original),
                       "despues": sum(len(f["texto"]) for f in contexto)},
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entradas", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--trazas", nargs="+", default=["traza_metalicidades.json", "traza_control.json"])
    parser.add_argument("--baseline-capturada", action="store_true")
    args = parser.parse_args(argv)
    corpus = json.loads((args.entradas / "ventanas_documentos.json").read_text(encoding="utf-8-sig"))
    resultados = []
    for nombre in args.trazas:
        ruta = args.entradas / nombre
        traza = json.loads(ruta.read_text(encoding="utf-8-sig"))
        resultado = comparar(traza, corpus, args.baseline_capturada)
        resultado["archivo_sha256"] = hashlib.sha256(ruta.read_bytes()).hexdigest()
        resultados.append(resultado)
    args.salida.write_text(json.dumps({"sin_llamadas_al_proveedor": True, "resultados": resultados},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for r in resultados:
        print(json.dumps({k: r[k] for k in ("traza_id", "objetivo", "contexto_real_reproducido", "mismo_control", "pasajes", "caracteres")}, ensure_ascii=True))


if __name__ == "__main__":
    main()
