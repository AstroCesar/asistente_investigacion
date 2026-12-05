from copy import deepcopy

import pytest

from servicio.contexto_parrafos import expandir_contexto
from servicio.estructura import leer


def preparar(texto, semilla, fuente="ensayo.md", version="v1"):
    organizada = leer(texto)
    organizada["huella"] = version
    f = {"numero": 8, "fuente": fuente, "version_documento": version, "texto": semilla}
    return f, {(fuente, version): organizada}


def test_contrato_texto_literal_fuente_version_y_ubicacion_sin_mutar_la_entrada():
    completo = "Smith (2021) measured conductivity 1.25 ± 0.12 units. The sample was small."
    f, estructuras = preparar("## Results\n\n" + completo, "conductivity 1.25 ± 0.12 units.")
    originales = deepcopy([f, estructuras])
    r = expandir_contexto([f], estructuras)[0]
    assert r["texto"] == completo
    assert (r["fuente"], r["version_documento"]) == ("ensayo.md", "v1")
    p = r["contexto_parrafo"]
    s = next(s for s in estructuras[("ensayo.md", "v1")]["secciones"] if s["id"] == p["seccion"])
    assert s["texto"][p["inicio"]:p["fin"]] == r["texto"]
    assert r["numero"] == 1 and [f, estructuras] == originales


def test_recupera_la_advertencia_del_mismo_parrafo_y_elimina_el_recorte():
    f, es = preparar("## Results\n\nSmith measured conductivity 1.25 ± 0.12. This is not a causal proof.",
                     "Smith measured conductivity 1.25 ± 0.12.")
    f["foco"] = f["texto"]
    r = expandir_contexto([f], es)[0]
    assert "not a causal proof" in r["texto"] and "foco" not in r


def test_no_agrega_la_explicacion_de_otra_propiedad_del_apartado_siguiente():
    f, es = preparar("## Conductivity\n\nThe conductivity was measured using a reference standard.\n\n"
                     "## Pressure\n\nPressure differences are caused by another correction.",
                     "The conductivity was measured using a reference standard.")
    r = expandir_contexto([f], es)[0]
    assert "Pressure" not in r["texto"] and r["secciones"][0]["titulo"] == "Conductivity"


def test_una_coincidencia_ambigua_conserva_el_fragmento_anterior():
    semilla = "The conductivity was measured using a reference standard."
    f, es = preparar("## One\n\n" + semilla + "\n\n## Two\n\n" + semilla, semilla)
    assert expandir_contexto([f], es)[0]["texto"] == semilla
    assert "contexto_parrafo" not in expandir_contexto([f], es)[0]


def test_la_seccion_de_origen_resuelve_una_frase_repetida():
    semilla = "The conductivity was measured using a reference standard."
    f, es = preparar("## One\n\n" + semilla + " Warning one.\n\n## Two\n\n" + semilla + " Warning two.", semilla)
    s = next(s for s in es[("ensayo.md", "v1")]["secciones"] if s["titulo"] == "Two")
    f["secciones"] = [{"id": s["id"]}]
    assert "Warning two" in expandir_contexto([f], es)[0]["texto"]


def test_una_version_distinta_no_se_usa_para_completar_el_texto():
    f, es = preparar("## Results\n\nConductivity is measured with a reference standard. New result.",
                     "Conductivity is measured with a reference standard.")
    es[("ensayo.md", "v1")]["huella"] = "v2"
    assert "contexto_parrafo" not in expandir_contexto([f], es)[0]


def test_un_parrafo_demasiado_largo_conserva_el_pasaje_anterior():
    semilla = "Conductivity is measured with a reference standard."
    f, es = preparar("## Results\n\n" + semilla + " Extended explanation." * 40, semilla)
    assert "contexto_parrafo" not in expandir_contexto([f], es, maximo_pasaje=100)[0]


def test_el_presupuesto_no_trunca_parrafos_ni_descarta_evidencia_anterior():
    semilla = "Conductivity is measured with a reference standard."
    f, es = preparar("## Results\n\n" + semilla + " Additional details are preserved as a whole.", semilla)
    r = expandir_contexto([f], es, maximo_total=len(semilla))
    assert r[0]["texto"] == semilla and "contexto_parrafo" not in r[0]


def test_dos_fragmentos_del_mismo_parrafo_no_lo_repiten():
    completo = "Conductivity is measured with a reference standard. The sample contains five measurements."
    a, es = preparar("## Results\n\n" + completo, "Conductivity is measured with a reference standard.")
    b = dict(a, texto="The sample contains five measurements.")
    assert len(expandir_contexto([a, b], es)) == 1


def test_no_deduplica_entre_fuentes_y_no_modifica_las_tablas():
    semilla = "Conductivity is measured with a reference standard."
    a, es = preparar("## Results\n\n" + semilla + " Details.", semilla)
    b, otra = preparar("## Results\n\n" + semilla + " Details.", semilla, fuente="otro.md")
    es.update(otra)
    tabla = dict(a, texto="| Name | Conductivity |\n|---|---|\n| A | 1.25 |", tabla_completa=True)
    r = expandir_contexto([a, b, tabla], es)
    assert len(r) == 3 and r[2]["texto"] == tabla["texto"]
    assert "contexto_parrafo" not in r[2]


def test_limites_invalidos_fallan_sin_producir_contexto():
    with pytest.raises(ValueError):
        expandir_contexto([], {}, maximo_total=0)


def test_usa_el_fragmento_original_antes_de_la_union_con_el_vecino_solapado():
    completo = "Smith measured conductivity 1.25 ± 0.12 units. The sample was small."
    semilla = "conductivity 1.25 ± 0.12 units."
    f, es = preparar("## Results\n\n" + completo, semilla + "\n\n" + semilla)
    f["semilla_parrafo"] = semilla
    r = expandir_contexto([f], es)[0]
    assert r["texto"] == completo and "semilla_parrafo" not in r


def test_sin_version_de_origen_no_completa_un_fragmento():
    semilla = "Conductivity is measured with a reference standard."
    f, es = preparar("## Results\n\n" + semilla + " Details.", semilla, version="")
    assert "contexto_parrafo" not in expandir_contexto([f], es)[0]


def test_comparar_no_agrega_causas_de_otra_propiedad_del_mismo_parrafo():
    semilla = "We adopted the conductivity measured in the previous study."
    f, es = preparar("## Pressure\n\n" + semilla + " Pressure differences are due to the correction.", semilla)
    r = expandir_contexto([f], es, propiedad="conductivity")[0]
    assert "contexto_parrafo" not in r and "due to" not in r["texto"]


def test_un_resultado_reservado_puede_conservar_su_atribucion_en_la_introduccion():
    completo = "Smith measured conductivity 1.25 ± 0.12 units. Its sample was small."
    f, es = preparar("## Introduction\n\n" + completo, "conductivity 1.25 ± 0.12 units.")
    f["aspecto_comparacion"] = "resultados"
    assert expandir_contexto([f], es, propiedad="conductivity")[0]["texto"] == completo


def test_un_encabezado_repetido_en_el_fragmento_no_oculta_su_parrafo():
    completo = "Conductivity was measured with a reference standard. The sample was small."
    f, es = preparar("## Results\n\n" + completo, "## Results\n\nConductivity was measured with a reference standard.")
    assert expandir_contexto([f], es)[0]["texto"] == completo
