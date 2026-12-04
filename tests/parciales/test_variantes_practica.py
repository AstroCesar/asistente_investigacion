"""Variantes de las preguntas de práctica, sin red ni modelo externo."""

import pytest

from servicio import logica


@pytest.fixture(autouse=True)
def memoria_limpia():
    logica._documentos.clear()
    logica._identificadores.clear()
    yield
    logica._documentos.clear()
    logica._identificadores.clear()


def test_intervalo_sin_tilde_conserva_el_dato_y_la_fuente():
    logica._documentos["plan.txt"] = (
        "Para ensayar una observación de tránsito se planifican tomas cada "
        "10 minutos. Se anota la hora de cada toma. "
        "Esta práctica no confirma la detección de un planeta real."
    )

    respuesta, fuentes = logica.responder("¿Cada cuanto se planifican las tomas?")

    assert "10 minutos" in respuesta
    assert fuentes == ["plan.txt"]


def test_tener_una_fila_a2_no_inventa_la_hora_de_la_toma():
    logica._documentos["sesion.md"] = (
        "| Toma | Filtro | Nota |\n|---|---|---|\n| A2 | rojo | prueba |"
    )

    assert logica.responder("¿A qué hora se hizo la toma A2?") == (
        logica.SIN_CONTEXTO, []
    )
