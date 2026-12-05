from collections import Counter

from servicio.comparacion import priorizar
from servicio.recuperacion import combinar


def pasaje(id_, texto, ordinal, doc="a"):
    return {"id": id_, "texto": texto, "ordinal": ordinal, "documento_id": doc,
            "fuente": doc + ".md", "titulo": "Estudio", "seccion": id_, "es_tabla": False}


CONSULTAS = ["conductivity comparison limitations", "conductivity uncertainties systematic errors"]
NECESIDADES = ["limitations", "conductivity comparison", "observational limits"]


def test_reserva_calibracion_de_la_propiedad_aunque_el_ranking_prefiera_otros_limites():
    ruido = [pasaje(f"r{i}", "The sample has limitations on distance and age.", i * 3) for i in range(8)]
    metodo = pasaje("metodo", "Conductivity was derived using three different calibrations.", 40)
    error = pasaje("error", "Conductivity has a systematic error of 0.3 units.", 50)
    muestra = pasaje("muestra", "The conductivity sample contains only five independent measurements.", 60)
    opciones = ruido + [metodo, error, muestra]
    seleccion = combinar(opciones, [[u["id"] for u in ruido]], CONSULTAS, objetivo="comparacion",
                         limite_por_fuente=5, necesidades=NECESIDADES, comparacion_por_aspectos=True)
    assert {"metodo", "error", "muestra"} <= {u["id"] for u in seleccion}
    assert len(seleccion) <= 5


def test_no_atribuye_a_la_propiedad_un_error_que_la_frase_asigna_a_otra_medicion():
    mezclado = pasaje("otro", "Conductivity was reported. Distance has systematic errors.", 0)
    metodo = pasaje("metodo", "Conductivity calibration uses reference standards.", 5)
    opciones = [mezclado, metodo]
    seleccion = priorizar(opciones, CONSULTAS, NECESIDADES, Counter(), 5)
    assert metodo in seleccion
    assert mezclado not in seleccion


def test_cada_fuente_reserva_su_evidencia_sin_exceder_el_presupuesto_total():
    opciones = [pasaje(doc + tipo, texto, n * 5, doc) for doc in ("a", "b")
        for n, (tipo, texto) in enumerate([
            ("m", "Conductivity calibration follows a reference method."),
            ("e", "Conductivity has systematic errors."),
            ("s", "The conductivity sample has five measurements."),
            ("r", "Distance estimates are uncertain.")])]
    seleccion = combinar(opciones, [], CONSULTAS, objetivo="comparacion", limite_por_fuente=4,
                         necesidades=NECESIDADES, comparacion_por_aspectos=True)
    assert {"am", "bm", "ae", "be"} <= {u["id"] for u in seleccion}
    assert len(seleccion) <= 8


def test_las_no_detecciones_conservan_la_ruta_previa_de_casos_y_limites():
    assert priorizar([pasaje("a", "No signal was detected.", 0)], CONSULTAS,
                     ["absence of conductivity signal", "sample limits"], Counter(), 5) is None


def test_el_foco_es_literal_y_no_inventa_valores_ni_une_frases_de_otras_fuentes():
    u = pasaje("m", "Background. Conductivity calibration uses a reference standard. The error is 0.3 units.", 0)
    seleccion = priorizar([u], CONSULTAS, NECESIDADES, Counter(), 5)
    assert seleccion and seleccion[0]["foco"] in u["texto"]
    assert "0.3" in seleccion[0]["foco"]


def test_sin_una_propiedad_compartida_no_fuerza_aspectos_inferidos():
    assert priorizar([pasaje("m", "Conductivity calibration uses standards.", 0)],
        ["compare documents", "results from papers"], NECESIDADES, Counter(), 5) is None


def test_la_opcion_desactivada_conserva_la_seleccion_anterior():
    opciones = [pasaje("a", "Conductivity results.", 0), pasaje("b", "Sample limitations.", 5)]
    argumentos = {"objetivo": "comparacion", "necesidades": NECESIDADES}
    anterior = combinar(opciones, [], CONSULTAS, **argumentos)
    desactivada = combinar(opciones, [], CONSULTAS, comparacion_por_aspectos=False, **argumentos)
    assert [u["id"] for u in anterior] == [u["id"] for u in desactivada]


def test_una_consulta_sencilla_no_activa_el_selector_comparativo():
    opciones = [pasaje("a", "Conductivity results.", 0), pasaje("b", "Conductivity calibration.", 5)]
    seleccion = combinar(opciones, [], CONSULTAS, objetivo="metodo", necesidades=NECESIDADES,
                         comparacion_por_aspectos=True)
    assert not any("aspecto_comparacion" in u for u in seleccion)


def test_una_propiedad_que_causa_error_en_otra_no_se_trata_como_error_propio():
    edad = pasaje("edad", "Conductivity variations yielded an uncertainty in the inferred age.", 0)
    propio = pasaje("propio", "The uncertainty in conductivity is 0.3 units.", 5)
    metodo = pasaje("metodo", "Conductivity calibration uses a standard.", 10)
    seleccion = priorizar([edad, propio, metodo], CONSULTAS, NECESIDADES, Counter(), 5)
    assert propio in seleccion and edad not in seleccion


def test_un_indice_de_secciones_no_desplaza_al_metodo_aplicado():
    indice = pasaje("indice", "Methods for determining conductivity are described in Section 3.", 0)
    indice["seccion_tipo"] = "introduccion"
    aplicado = pasaje("aplicado", "We obtained conductivity using three calibrations.", 5)
    seleccion = priorizar([indice, aplicado], CONSULTAS, NECESIDADES, Counter(), 5)
    assert aplicado in seleccion and indice not in seleccion


def test_prioriza_comparar_calibraciones_frente_a_repetir_solo_una():
    unica = pasaje("unica", "We derived conductivity using the standard calibration.", 0)
    varias = pasaje("varias", "We obtained conductivity using three different calibrations.", 5)
    seleccion = priorizar([unica, varias], CONSULTAS, NECESIDADES, Counter({"unica": 1}), 5)
    assert varias in seleccion


def test_reconoce_un_encabezado_de_introduccion_aunque_su_tipo_sea_generico():
    indice = pasaje("indice", "The methods for determining conductivity are described in Section 3.", 0)
    indice.update(seccion_tipo="otra", seccion_titulo="1 Introduction")
    aplicado = pasaje("aplicado", "Conductivity calibration uses standards.", 5)
    assert indice not in priorizar([indice, aplicado], CONSULTAS, NECESIDADES, Counter(), 5)
