"""Control mecánico del material recuperable; no consulta modelos ni embeddings."""

import argparse
import json
import os
from pathlib import Path

from servicio.recuperacion import unidades_documento, anotar_secciones, combinar, terminos

VERSION = "revision-local-v3"


def revisar(trozos, estructura, reunir_tabla):
    doc = {"documento_id": "documento", "fuente": "archivo", "titulo": "Documento"}
    unidades, _ = unidades_documento(doc, trozos, reunir_tabla)
    anotar_secciones(unidades, estructura)
    incidencias = []
    if len(estructura.get("fragmentos", [])) != len(trozos):
        incidencias.append("El mapa de fragmentos no coincide con el documento activo.")
    prosa = [u for u in unidades if not u["es_tabla"]]
    sin_apartado = sum(not u.get("seccion") for u in prosa)
    if sin_apartado:
        incidencias.append(f"Hay {sin_apartado} fragmento(s) de prosa sin apartado identificado.")
    tablas_dudosas = sum(t["estado"] != "identificada" for t in estructura["tablas"])
    if tablas_dudosas:
        incidencias.append(f"Hay {tablas_dudosas} tabla(s) con filas que no coinciden con sus columnas.")
    candidatas = [s for s in estructura["secciones"] if s["nivel"] > 0
                  and s["tipo"] != "bibliografia" and len(s["texto"].strip()) >= 100
                  and any(u.get("seccion") == s["id"] for u in prosa)]
    indices = sorted({0, len(candidatas) // 2, len(candidatas) - 1}) if candidatas else []
    sondas = []
    for n in indices:
        s = candidatas[n]
        claves = list(dict.fromkeys(t for t in terminos(s["texto"]) if len(t) > 3))[:8]
        consulta = s["titulo"] + " " + " ".join(claves)
        seleccion = combinar(unidades, [], [consulta], limite_por_fuente=3)
        contexto = list(seleccion)
        por_ordinal = {u["ordinal"]: u for u in unidades}
        for u in seleccion:
            vecino = por_ordinal.get(u["ordinal"] + 1)
            if not u["es_tabla"] and vecino and not vecino["es_tabla"]:
                contexto.append(vecino)
        encontrada = any(s["id"] in u.get("secciones_contenidas", []) for u in contexto)
        sondas.append({"apartado": s["titulo"], "consulta_local": consulta,
                       "localizado": encontrada, "pasajes": [u["id"] for u in seleccion]})
    no_localizadas = sum(not s["localizado"] for s in sondas)
    if no_localizadas:
        incidencias.append(f"{no_localizadas} sonda(s) léxicas no localizaron su apartado.")
    return {"version": VERSION, "estado": "revisar" if incidencias else "sin_incidencias_mecanicas",
            "fragmentos": len(trozos), "prosa_sin_apartado": sin_apartado,
            "siglas_definidas": len(estructura.get("siglas", {})), "tablas": len(estructura["tablas"]),
            "sondas_ejecutadas": len(sondas), "sondas_localizadas": sum(s["localizado"] for s in sondas),
            "sondas": sondas, "incidencias": incidencias,
            "alcance": "Control local de estructura y acceso léxico. No valida respuestas científicas ni recuperación semántica.",
            "llamadas_al_proveedor": 0}


def resumen(revision):
    return {k: revision[k] for k in ("version", "estado", "sondas_ejecutadas", "sondas_localizadas",
                                    "incidencias", "alcance", "llamadas_al_proveedor")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directorio", default=os.getenv("RAG_DIRECTORIO", "datos_rag"))
    parser.add_argument("--catalogo", default=os.getenv("RAG_CATALOGO", "ensayo"))
    args = parser.parse_args()
    directorio = Path(args.directorio)
    if not (directorio / "chroma.sqlite3").is_file():
        parser.error("No existe un índice local en ese directorio.")
    import chromadb
    from chromadb.config import Settings
    from servicio.rag import Catalogo
    cliente = chromadb.PersistentClient(path=str(directorio), settings=Settings(anonymized_telemetry=False))
    coleccion = cliente.get_collection("catalogo-" + args.catalogo, embedding_function=None)

    class SoloLocal:
        modelo_embeddings = coleccion.metadata["embedding_firma"].rsplit(":", 1)[0]

        def vectores(self, *args, **kwargs):
            raise RuntimeError("Esta comprobación no permite llamadas de embeddings.")

    c = Catalogo(directorio, args.catalogo, SoloLocal())
    resultados = [{"documento_id": d["documento_id"], "fuente": d["fuente"],
                   "revision": c.revisar_recuperacion(d["documento_id"])} for d in c.inventario()]
    print(json.dumps({"catalogo": c.nombre, "documentos": resultados,
                      "llamadas_al_proveedor": 0}, ensure_ascii=False, indent=2))
    return 0 if resultados and all(r["revision"]["estado"] == "sin_incidencias_mecanicas" for r in resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
