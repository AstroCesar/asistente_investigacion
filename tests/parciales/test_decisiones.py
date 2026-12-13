"""Pruebas de las funciones del verificador de decisiones.

Las siete del enunciado, con los identificadores de mi proyecto, y una
mia: que declaradas() no lea el documento que verifica. Esa es la que
importa de verdad, porque un documento que se comprueba a si mismo
siempre cuadra.
"""

import verificar_decisiones as v


def test_las_decisiones_se_leen_con_sus_campos():
    decisiones = v.leer_decisiones()
    assert "D-01" in decisiones
    assert decisiones["D-01"]["Estado"] == "vigente"
    assert "LIM-01" in decisiones["D-02"]["Costo"]


def test_una_decision_sin_costo_no_pasa():
    decisiones = {
        f"D-0{i}": {"Estado": "vigente", "Contexto": "x",
                    "Decisión": "x", "Alternativas descartadas": "x"}
        for i in range(1, 6)
    }
    ok, evidencia = v.decisiones_completas(decisiones)
    assert not ok
    assert "Costo" in evidencia


def test_las_limitaciones_se_leen_de_la_tabla():
    filas = v.leer_limitaciones()
    assert filas["LIM-01"]["riesgo"] == "R-11"
    assert "transferencia:T-03" in filas["LIM-01"]["origen"]


def test_toda_limitacion_declarada_esta_registrada():
    ok, evidencia = v.limitaciones_completas(v.leer_limitaciones())
    assert ok, evidencia


def test_una_limitacion_declarada_y_no_registrada_se_nombra():
    filas = v.leer_limitaciones()
    filas.pop("LIM-02")
    ok, evidencia = v.limitaciones_completas(filas)
    assert not ok
    assert "ataques:A-07" in evidencia


def test_un_id_dentro_de_otra_palabra_no_cuenta_como_decision():
    """DOC-01 y PED-1001 no son decisiones."""
    texto = "El documento DOC-01 del pedido PED-1001 y la decision D-03."
    assert v.ID_D.findall(texto) == ["D-03"]


def test_el_riesgo_debe_listar_los_origenes_de_la_limitacion(
    monkeypatch,
):
    sin_t03 = [
        dict(r, limites=[x for x in r.get("limites", []) if x != "T-03"])
        if r["id"] == "R-11" else r
        for r in v.riesgos.RIESGOS
    ]
    monkeypatch.setattr(v.riesgos, "RIESGOS", sin_t03)
    ok, evidencia = v.limitaciones_utiles(v.leer_limitaciones())
    assert not ok
    assert "T-03" in evidencia


def test_declaradas_no_lee_el_documento_de_limitaciones(monkeypatch):
    """Las fuentes mandan; el documento no se comprueba a si mismo."""
    monkeypatch.setattr(
        v, "LIMITACIONES", v.Path("docs/no_existe_a_proposito.md")
    )
    origenes = v.declaradas()
    assert "ataques:A-07" in origenes
    assert "transferencia:T-03" in origenes
