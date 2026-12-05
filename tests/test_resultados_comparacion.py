from collections import Counter

from servicio.comparacion import priorizar
from servicio.resultados_comparacion import elegir, mediciones


def pasaje(id_, texto, ordinal=0, **extras):
    return {"id": id_, "texto": texto, "ordinal": ordinal, "documento_id": "a",
            "fuente": "ensayo.md", "titulo": "Sensor AX-701", "es_tabla": False, **extras}


def test_reconoce_valor_e_incertidumbre_sin_convertir_ni_redondear():
    u = pasaje("a", r"Conductivity is -1.25\pm 0.12 units; another conductivity is −1.18 ± 0.03 units.")
    ds = mediciones(u, {"conductivity"})
    assert [(d["valor"], d["incertidumbre"]) for d in ds] == [("-1.25", "0.12"), ("−1.18", "0.03")]
    assert all(d["literal"] == u["texto"][d["inicio"]:d["fin"]] for d in ds)


def test_no_confunde_un_anio_o_un_valor_sin_error_con_una_medicion_completa():
    assert mediciones(pasaje("a", "In 2021 conductivity was reported as 1.25 units."), {"conductivity"}) == []


def test_descarta_un_error_numerico_lejos_de_la_propiedad():
    u = pasaje("a", "Pressure is 8.22 ± 0.46. " + "Other information. " * 20 + "Conductivity has no value.")
    assert mediciones(u, {"conductivity"}) == []


def test_no_cuenta_otras_cantidades_cercanas_del_mismo_parrafo():
    u = pasaje("a", "Conductivity was 1.25 ± 0.12. Another study reported a pressure of 8.23 ± 0.46, "
                       "speed of 324.9 ± 0.8, but higher conductivity of 1.18 ± 0.03.")
    assert [(d["valor"], d["incertidumbre"]) for d in mediciones(u, {"conductivity"})] == [
        ("1.25", "0.12"), ("1.18", "0.03")]


def test_la_introduccion_puede_contener_resultados_ajenos_con_su_atribucion():
    texto = "Smith (2021) measured conductivity 1.25 ± 0.12. Jones (2022) reported conductivity 1.18 ± 0.03."
    u = pasaje("historicos", texto, seccion_tipo="introduccion", seccion_titulo="1 Introduction", foco="Conductivity")
    metodo = pasaje("metodo", "Conductivity calibration uses a reference standard.", 5)
    seleccion = priorizar([u, metodo], ["conductivity comparison", "conductivity uncertainty"],
                         ["published conductivity values", "measurement methods"], Counter(), 5)
    assert u in seleccion and "foco" not in u
    assert len(u["resultados_detectados"]) == 2
    assert u["texto"] == texto and u["aspecto_comparacion"] == "resultados"


def test_prefiere_el_pasaje_que_conserva_varias_mediciones_sobre_un_numero_aislado():
    uno = pasaje("uno", "Conductivity is 1.20 ± 0.04 units.")
    varios = pasaje("varios", "Conductivity was 1.25 ± 0.12 in 2021 and conductivity was 1.18 ± 0.03 in 2022.", 5)
    assert elegir([uno, varios], {"conductivity"}, Counter({"uno": 1})) is varios


def test_usa_una_sigla_definida_en_el_documento():
    u = pasaje("a", "EC is 1.25 ± 0.12 units.", siglas={"ec": "electrical conductivity"})
    assert mediciones(u, {"conductivity"})[0]["valor"] == "1.25"


def test_no_prioriza_una_tabla_parcial_como_registro_completo():
    u = pasaje("a", "Conductivity 1.25 ± 0.12", es_tabla=True, tabla_completa=False)
    assert elegir([u], {"conductivity"}, Counter()) is None
