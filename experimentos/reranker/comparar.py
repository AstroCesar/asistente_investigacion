"""Compara selección actual y un cross-encoder local sobre trazas ya guardadas."""

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import time

from servicio.rag import fragmentos_para_modelo, normalizar_cita
from servicio.recuperacion import combinar, puntuar_palabras


MODELO = "ms-marco-MultiBERT-L-12"


def cargar_tokenizador(carpeta):
    from tokenizers import Tokenizer, BertWordPieceTokenizer
    carpeta = Path(carpeta)
    config = json.loads((carpeta / "config.json").read_text(encoding="utf-8"))
    ajustes = json.loads((carpeta / "tokenizer_config.json").read_text(encoding="utf-8"))
    original = Tokenizer.from_file(str(carpeta / "tokenizer.json"))
    auditoria = {"vocab_json": original.get_vocab_size(), "vocab_modelo": config["vocab_size"], "reconstruido": False}
    vocabulario = carpeta / "vocab.txt"
    if config.get("model_type") == "bert" and vocabulario.is_file():
        canonico = BertWordPieceTokenizer(str(vocabulario), lowercase=ajustes.get("do_lower_case", False))
        if canonico.get_vocab_size() != config["vocab_size"]:
            raise ValueError("El vocabulario del archivo no coincide con el modelo.")
        if original.get_vocab() != canonico.get_vocab():
            original = canonico
            auditoria["reconstruido"] = True
        auditoria["mapeo_verificado_con_vocab"] = True
    if original.get_vocab_size() != config["vocab_size"]:
        raise ValueError("El tokenizador no corresponde al tamaño de vocabulario del modelo.")
    return original, auditoria


def etapas(traza):
    return {e["etapa"]: e["datos"] for e in traza["etapas"]}


def opciones(traza):
    datos = deepcopy(etapas(traza)["recuperacion"])
    unidades = datos.pop("candidatos")
    docs = {u["documento_id"] for u in unidades}
    parametros = {
        "objetivo": datos["objetivo"], "limite_por_fuente": max(1, min(5, 20 // max(1, len(docs)))),
        "tablas_preferidas": set(datos["tablas_preferidas"]) if datos["tablas_preferidas"] is not None else None,
        "secciones_cubiertas": {d: set(s) for d, s in datos["secciones_cubiertas"].items()},
        "prioridades": {u["documento_id"] for u in unidades if u["fuente"] in datos["propuestas"]},
        "necesidades": etapas(traza)["fuentes_candidatas"]["necesidades"],
        "rankings_necesidades": datos["rankings_necesidades"],
    }
    return unidades, datos, parametros


def preparar_pool(traza, limite=60):
    unidades, datos, parametros = opciones(traza)
    # Conserva la selección actual entre los candidatos del experimento.
    calculada = combinar(unidades, datos["rankings"], datos["consultas"], **parametros)
    produccion = deepcopy(etapas(traza).get("seleccion", calculada))
    por_id = {u["id"]: u for u in unidades}
    elegibles = {}
    for u in unidades:
        contenidos = set(u.get("secciones_contenidas", []))
        cubiertos = parametros["secciones_cubiertas"].get(u["documento_id"], set())
        if contenidos and not contenidos - cubiertos:
            continue
        if datos["objetivo"] == "lista" and parametros["tablas_preferidas"] is not None:
            if u.get("tabla_completa") and u["id"] not in parametros["tablas_preferidas"]:
                continue
        elegibles[u["id"]] = u
    grupos = [[u["id"] for u in produccion]]
    for consulta in datos["consultas"]:
        puntos = puntuar_palabras(list(elegibles.values()), [consulta])
        grupos.append(sorted((i for i in elegibles if puntos[i] > 0), key=lambda i: (-puntos[i], i)))
    grupos.extend(datos["rankings"])
    seleccion, vistos, textos = [], set(), set()

    def agregar(id_):
        if id_ not in elegibles or id_ in vistos or len(seleccion) >= limite:
            return
        u = por_id[id_]
        clave = (u["documento_id"], " ".join(u["texto"].split()))
        if clave in textos:
            return
        vistos.add(id_); textos.add(clave); seleccion.append(u)

    for id_ in grupos[0]:
        agregar(id_)
    for n in range(max((len(g) for g in grupos[1:]), default=0)):
        for grupo in grupos[1:]:
            if n < len(grupo):
                agregar(grupo[n])
    baseline = combinar(seleccion, datos["rankings"], datos["consultas"], **parametros)
    return seleccion, baseline, produccion


def texto_para_reranker(u, consulta):
    # Las definiciones provienen del propio archivo; no añade un glosario temático.
    normal = consulta.casefold()
    siglas = [f"{s} = {e}" for s, e in u.get("siglas", {}).items()
              if e in normal or all(p in normal for p in e.split())]
    return "\n".join([u.get("titulo", ""), u.get("seccion_titulo", ""), *siglas[:4], u["texto"]])


def ventanas_para_modelo(tokenizador, consulta, texto, maximo=512, solapamiento=64):
    query = tokenizador.encode(consulta, add_special_tokens=False)
    if len(query.ids) >= maximo // 2:
        raise ValueError("La consulta es demasiado larga para este reranker.")
    documento = tokenizador.encode(texto, add_special_tokens=False)
    margen = 8  # Al volver a codificar una subpalabra al inicio puede cambiar la segmentación.
    presupuesto = maximo - len(query.ids) - 3 - margen
    paso = max(1, presupuesto - min(solapamiento, presupuesto // 2))
    ventanas = []
    for inicio in range(0, len(documento.ids), paso):
        fin = min(inicio + presupuesto, len(documento.ids))
        a, b = documento.offsets[inicio][0], documento.offsets[fin - 1][1]
        parte = texto[a:b]
        if len(tokenizador.encode(consulta, parte).ids) > maximo:
            raise ValueError("Una ventana excede el límite del modelo.")
        ventanas.append(parte)
        if fin == len(documento.ids):
            break
    return ventanas or [""]


class RerankerONNX:
    def __init__(self, modelos):
        import onnxruntime as ort
        inicio = time.perf_counter()
        carpeta = Path(modelos) / MODELO
        archivo = carpeta / "flashrank-MultiBERT-L12_Q.onnx"
        if not archivo.is_file():
            raise FileNotFoundError("Falta el modelo local; este ejecutor no descarga archivos.")
        opciones = ort.SessionOptions()
        opciones.intra_op_num_threads = 4
        opciones.inter_op_num_threads = 1
        self.sesion = ort.InferenceSession(str(archivo), sess_options=opciones, providers=["CPUExecutionProvider"])
        self.tokenizador, auditoria = cargar_tokenizador(carpeta)
        config = json.loads((carpeta / "config.json").read_text())
        self.relleno_id = config["pad_token_id"]
        self.relleno = self.tokenizador.id_to_token(self.relleno_id)
        if self.relleno is None:
            raise ValueError("El modelo no tiene un símbolo de relleno válido.")
        self.tokenizador.enable_padding(pad_id=self.relleno_id, pad_token=self.relleno)
        auditoria["relleno"] = {"id": self.relleno_id, "simbolo": self.relleno}
        self.metadatos = {"modelo": MODELO, "sha256_onnx": hashlib.sha256(archivo.read_bytes()).hexdigest(),
                          "tokenizador": auditoria,
                          "carga_ms": round((time.perf_counter() - inicio) * 1000),
                          "versiones": {p: importlib.metadata.version(p) for p in ("onnxruntime", "tokenizers", "numpy")}}

    def ordenar(self, consulta, candidatos):
        import numpy as np
        inicio = time.perf_counter()
        self.tokenizador.no_padding()
        self.tokenizador.no_truncation()
        parejas = [(consulta, texto_para_reranker(u, consulta)) for u in candidatos]
        longitudes = [len(self.tokenizador.encode(a, b).ids) for a, b in parejas]
        propietarios, ventanas, cantidades = [], [], []
        for id_, (query, texto) in enumerate(parejas):
            partes = ventanas_para_modelo(self.tokenizador, query, texto)
            cantidades.append(len(partes))
            ventanas.extend((query, parte) for parte in partes)
            propietarios.extend([id_] * len(partes))
        self.tokenizador.enable_padding(pad_id=self.relleno_id, pad_token=self.relleno)
        self.tokenizador.enable_truncation(max_length=512)
        puntuaciones = [float("-inf")] * len(candidatos)
        for n in range(0, len(ventanas), 4):
            codigos = self.tokenizador.encode_batch(ventanas[n:n + 4])
            matrices = {"input_ids": np.asarray([e.ids for e in codigos], dtype=np.int64),
                        "attention_mask": np.asarray([e.attention_mask for e in codigos], dtype=np.int64),
                        "token_type_ids": np.asarray([e.type_ids for e in codigos], dtype=np.int64)}
            entradas = {i.name: matrices[i.name] for i in self.sesion.get_inputs()}
            logits = self.sesion.run(None, entradas)[0]
            if logits.shape[1] == 1:
                valores = 1 / (1 + np.exp(-np.clip(logits[:, 0], -80, 80)))
            else:
                exponenciales = np.exp(logits - np.max(logits, axis=1, keepdims=True))
                valores = exponenciales[:, 1] / np.sum(exponenciales, axis=1)
            for propietario, valor in zip(propietarios[n:n + 4], valores):
                puntuaciones[propietario] = max(puntuaciones[propietario], float(valor))
        if len(puntuaciones) != len(candidatos) or not all(np.isfinite(puntuaciones)):
            raise ValueError("El reranker no devolvió una puntuación finita por candidato.")
        orden = sorted(range(len(candidatos)), key=lambda i: (-puntuaciones[i], i))
        return [candidatos[i] for i in orden], {
            "duracion_ms": round((time.perf_counter() - inicio) * 1000),
            "puntuaciones": [{"id": candidatos[i]["id"], "score": puntuaciones[i], "tokens_originales": longitudes[i],
                              "ventanas": cantidades[i], "recortado_a_512": False} for i in orden],
            "pares_recortados": 0, "pasajes_mayores_a_512": sum(n > 512 for n in longitudes),
            "ventanas_evaluadas": len(ventanas), "agregacion": "maximo por pasaje",
        }


def contexto(seleccion, traza, ventanas):
    originales = etapas(traza)["contexto_original"]["fragmentos"]
    resumenes = [f for f in originales if f.get("secciones") and
                 all(s.get("tipo") == "resumen" for s in f["secciones"])]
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
        resultado.append({"fuente": u["fuente"], "texto": texto, "foco": u.get("foco", "")})
    return fragmentos_para_modelo(resumenes + resultado)


def evaluar(fragmentos, criterios):
    resultados = []
    for criterio in criterios:
        hallados = [i + 1 for i, f in enumerate(fragmentos)
                    if (not criterio.get("fuente") or f["fuente"] == criterio["fuente"])
                    and re.search(criterio["patron"], normalizar_cita(f["texto"]), re.I | re.S)]
        resultados.append({"criterio": criterio["id"], "encontrado": bool(hallados), "pasajes": hallados})
    return {"cumplidos": sum(r["encontrado"] for r in resultados), "total": len(resultados), "criterios": resultados}


def main():
    import resource  # El ejecutor de la comparación es el contenedor Linux.
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entradas", type=Path, required=True)
    parser.add_argument("--modelos", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    args = parser.parse_args()
    casos = json.loads(Path(__file__).with_name("casos.json").read_text(encoding="utf-8"))
    ventanas = json.loads((args.entradas / "ventanas_documentos.json").read_text(encoding="utf-8"))["ventanas"]
    modelo = RerankerONNX(args.modelos)
    resultados = []
    for caso in casos:
        traza = json.loads((args.entradas / caso["traza"]).read_text(encoding="utf-8"))
        pool, base, produccion = preparar_pool(traza)
        consulta = traza.get("pregunta", "") + "\n" + "\n".join(etapas(traza)["fuentes_candidatas"]["consultas"][:2])
        ordenados, medida = modelo.ordenar(consulta, pool)
        cantidad = len(base)
        alternativas = {"produccion_capturada": produccion, "actual_mismo_pool": base, "reranker_mismo_pool": ordenados[:cantidad]}
        contexto_capturado = etapas(traza).get("entrada_modelo", {}).get("fragmentos")
        def preparar_contexto(nombre, seleccion):
            return contexto_capturado if nombre == "produccion_capturada" and contexto_capturado is not None else contexto(seleccion, traza, ventanas)
        resultados.append({"id": caso["id"], "pregunta": traza.get("pregunta", ""), "traza": traza["id"],
            "sha256_traza": hashlib.sha256((args.entradas / caso["traza"]).read_bytes()).hexdigest(),
            "candidatos": len(pool), "seleccionados": cantidad, "medida_reranker": medida,
            "metodos": {nombre: {"ids": [u["id"] for u in seleccion],
                "fuentes": dict(Counter(u["fuente"] for u in seleccion)),
                "cobertura": evaluar(preparar_contexto(nombre, seleccion), caso["criterios"]),
                "cobertura_top5": evaluar(contexto(seleccion[:5], traza, ventanas), caso["criterios"])}
                for nombre, seleccion in alternativas.items()}})
    informe = {"modelo": modelo.metadatos, "casos": resultados, "llamadas_proveedor_comparacion": 0,
               "memoria_max_mib": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1),
               "alcance": "Cobertura de criterios conocidos en dos trazas; no evalúa respuestas nuevas ni acredita otros catálogos."}
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"modelo": MODELO, "casos": [{"id": r["id"], "candidatos": r["candidatos"],
        "ms": r["medida_reranker"]["duracion_ms"], "recortados": r["medida_reranker"]["pares_recortados"],
        "cobertura": {m: v["cobertura"]["cumplidos"] for m, v in r["metodos"].items()}}
        for r in resultados]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
