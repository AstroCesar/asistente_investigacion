"""Compara contextos guardados sin consultar al proveedor ni cambiar el índice."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from servicio.contexto_parrafos import expandir_contexto
from servicio.rag import fragmentos_para_modelo


def ensayar(traza, corpus, estructuras):
    e = {x["etapa"]: x["datos"] for x in traza["etapas"]}
    assert e["catalogo"]["versiones_activas"] == corpus["versiones_activas"]
    originales = e["contexto_original"]["fragmentos"]
    antes = fragmentos_para_modelo(originales)
    pares = lambda fs: [(f["fuente"], f["texto"]) for f in fs]
    assert pares(antes) == pares(e["entrada_modelo"]["fragmentos"]), "El contexto anterior no coincide"
    por_version = {(s["documento_id"], s["huella"]): s for s in estructuras.values()}
    mapa = {}
    for d in e["fuentes_candidatas"]["documentos"]:
        huella = corpus["versiones_activas"][d["documento_id"]]
        mapa[(d["fuente"], huella)] = por_version[(d["documento_id"], huella)]

    # Reproduce la unión anterior para ubicar la semilla original, antes del vecino.
    semillas, cubiertos = {}, set()
    for u in e["seleccion"]:
        doc, n = u["documento_id"], u["ordinal"]
        if (doc, n) in cubiertos:
            continue
        texto = u["texto"]
        if not u["es_tabla"]:
            vecinos = [n]
            siguiente = corpus["ventanas"][doc].get(str(n + 1), "")
            if siguiente and (doc, n + 1) not in cubiertos and not any(l.startswith("|") for l in siguiente.splitlines()):
                vecinos.append(n + 1)
            texto = "\n\n".join(corpus["ventanas"][doc][str(i)] for i in vecinos)
            cubiertos.update((doc, i) for i in vecinos)
            semillas[(u["fuente"], texto)] = u.get("foco") or u["texto"]
    preparados = deepcopy(originales)
    for f in preparados:
        if semilla := semillas.get((f["fuente"], f["texto"])):
            f["semilla_parrafo"] = semilla
    propiedad = e["plan"].get("tema", "") if e["plan"].get("objetivo") == "comparacion" else None
    nuevos = expandir_contexto(preparados, mapa, propiedad=propiedad)
    if e["plan"].get("objetivo") == "comparacion":
        from servicio.comparacion import filtrar_propiedad
        nuevos = filtrar_propiedad(nuevos, e["recuperacion"]["consultas"], e["plan"].get("tema", ""))
    for n, f in enumerate(nuevos, 1):
        f["numero"] = n
    despues = fragmentos_para_modelo(nuevos)
    verificados = []
    for f in despues:
        if p := f.get("contexto_parrafo"):
            organizada = mapa[(f["fuente"], f["version_documento"])]
            s = next(s for s in organizada["secciones"] if s["id"] == p["seccion"])
            assert f["texto"] == s["texto"][p["inicio"]:p["fin"]]
            verificados.append({"fuente": f["fuente"], "seccion": s["titulo"], "caracteres": len(f["texto"])})
    assert sum(len(f["texto"]) for f in despues) <= max(24000, sum(len(f["texto"]) for f in antes))
    return {"traza": traza["id"], "pregunta": traza.get("pregunta", ""), "contexto_anterior_reproducido": True,
            "antes": antes, "despues": despues, "parrafos_literales_verificados": verificados,
            "pasajes": {"antes": len(antes), "despues": len(despues)},
            "caracteres": {"antes": sum(len(f["texto"]) for f in antes),
                            "despues": sum(len(f["texto"]) for f in despues)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entradas", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    leer = lambda n: json.loads((args.entradas / n).read_text(encoding="utf-8-sig"))
    corpus, estructuras = leer("ventanas_documentos.json"), leer("estructuras.json")
    trazas = [json.loads(l) for l in (args.entradas / "trazas_anteriores.jsonl").read_text(encoding="utf-8-sig").splitlines()]
    resultados = [ensayar(t, corpus, estructuras) for t in trazas]
    args.salida.write_text(json.dumps({"llamadas_al_proveedor": 0, "resultados": resultados},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for r in resultados:
        print(json.dumps({k: r[k] for k in ("traza", "pasajes", "caracteres", "parrafos_literales_verificados")}, ensure_ascii=True))


if __name__ == "__main__":
    main()
