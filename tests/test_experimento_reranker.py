from copy import deepcopy
import json

from experimentos.reranker.comparar import preparar_pool, evaluar, texto_para_reranker, contexto, cargar_tokenizador, ventanas_para_modelo


def traza_minima():
    candidatos = [{"id": f"d:{i}", "documento_id": "d", "fuente": "ensayo.md", "titulo": "Ensayo",
                   "texto": f"Sensor reading {i}", "ordinal": i, "es_tabla": False} for i in range(12)]
    return {"etapas": [
        {"etapa": "fuentes_candidatas", "datos": {"necesidades": []}},
        {"etapa": "recuperacion", "datos": {"candidatos": candidatos,
            "rankings": [[u["id"] for u in candidatos]], "consultas": ["sensor reading"], "objetivo": "pasaje",
            "rankings_necesidades": {}, "tablas_preferidas": None, "secciones_cubiertas": {}, "propuestas": []}},
        {"etapa": "contexto_original", "datos": {"fragmentos": []}},
    ]}


def test_el_pool_conserva_la_seleccion_actual_sin_modificar_la_traza():
    original = traza_minima(); copia = deepcopy(original)
    pool, base, produccion = preparar_pool(original, limite=8)
    assert len(pool) <= 8 and len({u["id"] for u in pool}) == len(pool)
    assert {u["id"] for u in produccion} <= {u["id"] for u in pool}
    assert original == copia and len(base) <= 5


def test_los_candidatos_excluidos_del_contexto_no_reaparecen_en_el_pool():
    traza = traza_minima(); datos = traza["etapas"][1]["datos"]
    datos["secciones_cubiertas"] = {"d": ["resumen"]}
    datos["candidatos"][0]["secciones_contenidas"] = ["resumen"]
    pool, _, _ = preparar_pool(traza)
    assert "d:0" not in {u["id"] for u in pool}


def test_las_definiciones_de_siglas_vienen_del_documento():
    u = {"texto": "DO remained low.", "siglas": {"do": "dissolved oxygen", "hp": "heat pump"}}
    texto = texto_para_reranker(u, "dissolved oxygen values")
    assert "do = dissolved oxygen" in texto and "heat pump" not in texto
    assert u["texto"] == "DO remained low."


def test_un_dato_de_otra_fuente_no_cumple_un_criterio_restringido():
    resultado = evaluar([{"fuente": "otro.md", "texto": "La medida es -0.73."}],
                        [{"id": "medida", "fuente": "ensayo.md", "patron": "-0\\.73"}])
    assert resultado["cumplidos"] == 0


def test_el_contexto_aplica_el_mismo_vecino_y_foco_a_ambos_metodos():
    traza = traza_minima(); candidato = traza["etapas"][1]["datos"]["candidatos"][0]
    candidato.update(texto="Sensor reading 0", foco="Sensor reading 0")
    salida = contexto([candidato], traza, {"d": {"0": "Sensor reading 0", "1": "More details."}})
    assert salida == [{"fuente": "ensayo.md", "texto": "Sensor reading 0"}]
    assert candidato["texto"] == "Sensor reading 0"


def preparar_tokenizador(tmp_path, intercambiar):
    from tokenizers import BertWordPieceTokenizer
    vocabulario = ["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]", "sensor", "reading"]
    (tmp_path / "vocab.txt").write_text("\n".join(vocabulario) + "\n", encoding="utf-8")
    tokenizador = BertWordPieceTokenizer(str(tmp_path / "vocab.txt"), lowercase=True)
    datos = json.loads(tokenizador.to_str())
    if intercambiar:
        v = datos["model"]["vocab"]
        v["sensor"], v["reading"] = v["reading"], v["sensor"]
    (tmp_path / "tokenizer.json").write_text(json.dumps(datos), encoding="utf-8")
    (tmp_path / "config.json").write_text(json.dumps({"model_type": "bert", "vocab_size": len(vocabulario)}))
    (tmp_path / "tokenizer_config.json").write_text(json.dumps({"do_lower_case": True}))


def test_detecta_un_mapeo_incorrecto_aunque_el_numero_de_tokens_coincida(tmp_path):
    preparar_tokenizador(tmp_path, True)
    tokenizador, informe = cargar_tokenizador(tmp_path)
    assert informe["reconstruido"]
    assert tokenizador.token_to_id("sensor") == 5 and tokenizador.token_to_id("reading") == 6


def test_conserva_un_tokenizador_cuyo_mapeo_ya_es_correcto(tmp_path):
    preparar_tokenizador(tmp_path, False)
    _, informe = cargar_tokenizador(tmp_path)
    assert not informe["reconstruido"] and informe["mapeo_verificado_con_vocab"]


def test_las_ventanas_conservan_el_final_y_son_texto_literal(tmp_path):
    preparar_tokenizador(tmp_path, False)
    tokenizador, _ = cargar_tokenizador(tmp_path)
    texto = "sensor reading " * 70 + "sensor final -0.73"
    ventanas = ventanas_para_modelo(tokenizador, "sensor", texto, maximo=32, solapamiento=4)
    assert len(ventanas) > 1 and ventanas[-1].endswith("final -0.73")
    assert all(v in texto and len(tokenizador.encode("sensor", v).ids) <= 32 for v in ventanas)


def test_la_seleccion_capturada_no_se_sustituye_por_una_reproduccion():
    traza = traza_minima()
    capturada = deepcopy(traza["etapas"][1]["datos"]["candidatos"][0])
    capturada["foco"] = "Foco de la petición original"
    traza["etapas"].append({"etapa": "seleccion", "datos": [capturada]})
    _, _, produccion = preparar_pool(traza)
    assert produccion == [capturada] and produccion[0] is not capturada
