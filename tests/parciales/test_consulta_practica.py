"""Las dos preguntas fijas de la API actual, sin HTTP."""

import pytest

from servicio import logica


@pytest.fixture(autouse=True)
def memoria_limpia():
    logica._documentos.clear()
    logica._identificadores.clear()
    yield
    logica._documentos.clear()
    logica._identificadores.clear()


def test_intervalo_con_fuente():
    logica._documentos["plan.txt"] = (
        "Para ensayar una observación de tránsito se planifican tomas cada "
        "10 minutos. Se anota la hora de cada toma. "
        "Esta práctica no confirma la detección de un planeta real."
    )
    respuesta, fuentes = logica.responder("¿Cada cuánto se planifican las tomas?")
    assert "10 minutos" in respuesta
    assert fuentes == ["plan.txt"]


def test_filtro_a2_con_fuente():
    logica._documentos["sesion.md"] = "| Toma | Filtro | Nota |\n|---|---|---|\n| A2 | rojo | prueba |"
    respuesta, fuentes = logica.responder("¿Qué filtro figura en la toma A2?")
    assert "rojo" in respuesta
    assert fuentes == ["sesion.md"]


def test_pregunta_fuera_del_material_se_abstiene():
    assert logica.responder("¿Por qué brilla el Sol?") == (logica.SIN_CONTEXTO, [])


def test_contrato_respuesta_y_fuentes_en_todas_las_ramas():
    logica._documentos["sesion.md"] = "| Toma | Filtro | Nota |\n|---|---|---|\n| A2 | rojo | prueba |"
    for pregunta in ("¿Qué filtro figura en la toma A2?", "¿Por qué brilla el Sol?"):
        salida = logica.responder(pregunta)
        assert isinstance(salida, tuple) and len(salida) == 2
        texto, fuentes = salida
        assert isinstance(texto, str) and texto
        assert isinstance(fuentes, list)
        assert all(isinstance(fuente, str) and fuente for fuente in fuentes)
        if not fuentes:
            assert texto == logica.SIN_CONTEXTO
