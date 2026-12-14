"""Fija lo que mide cada regla del medidor del guion.

Lo mio, ademas de las del enunciado: su proyecto se protege de que
"PED-1001" se lea como una decision, y yo no tengo pedidos. Mis
trampas son otras dos y las pruebo las dos: que un identificador de
documento "DOC-01" no se cuele como D-01, y que un identificador de
tres cifras si se vea, porque mi transferencia ya va por T-43 y el
patron de dos digitos del enunciado dejaria de verlos en silencio el
dia que pase de T-99.
"""

import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (
        m.secciones_y_tiempo, m.palabras_por_seccion,
        m.identificadores, m.riesgos_mayores, m.diapositivas,
        m.pendientes_y_secretos,
    ):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace(
        "## 2. Arquitectura",
        "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura",
    )
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(
        TEXTO.replace("## 2. Arquitectura (2 min)",
                      "## 2. Arquitectura (3 min)")
    )
    assert not ok
    assert "9" in evidencia


def test_un_identificador_inventado_se_nombra():
    ok, evidencia = m.identificadores(TEXTO.replace("D-06", "D-99"))
    assert not ok
    assert "D-99 no existe" in evidencia


def test_doc_01_no_se_confunde_con_una_decision():
    """Mi servicio devuelve identificadores DOC-; no son decisiones."""
    assert m.citados("El documento DOC-01 y la decision D-03") == {"D-03"}


def test_un_identificador_de_tres_cifras_se_ve():
    """El dia que la transferencia pase de T-99 no quiero silencio."""
    assert m.citados("La observacion T-100 lo cuenta") == {"T-100"}


def test_si_falta_uno_de_los_tres_riesgos_altos_falla():
    ok, evidencia = m.riesgos_mayores(TEXTO.replace("R-11", "R-05"))
    assert not ok
    assert "R-11" in evidencia


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_una_tecnologia_que_no_uso_se_nombra():
    """Chroma y LangGraph si estan; Redis no, y ademas prueba que la
    regla busca la palabra entera: "Redis" vive dentro de
    "Redistribuye" en servicio/recuperacion.py."""
    ok, evidencia = m.tecnologias(TEXTO + "\nLa cache usa Redis.")
    assert not ok
    assert "Redis" in evidencia


def test_el_congelado_del_gate_2_no_cuenta_como_uso():
    """kubernetes==37.0.2 esta en requirements-gate2.txt y no lo uso."""
    ok, evidencia = m.tecnologias(TEXTO + "\nDesplegamos en Kubernetes.")
    assert not ok
    assert "Kubernetes" in evidencia


def test_un_guion_sin_tecnologias_no_pasa_en_vacio():
    ok, _ = m.tecnologias("Un guion que no nombra herramientas.")
    assert not ok


def test_demasiadas_diapositivas_fallan():
    extra = TEXTO + "\n".join(
        f"| {n} | Cierre | De mas |" for n in range(7, 11)
    )
    ok, evidencia = m.diapositivas(extra)
    assert not ok
    assert "maximo es 8" in evidencia


def test_una_marca_de_pendiente_se_nombra():
    ok, evidencia = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR] esto.")
    assert not ok
    assert "pendiente" in evidencia
