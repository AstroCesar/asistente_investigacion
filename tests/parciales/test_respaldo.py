"""El respaldo es explícito y conserva el contrato de respuesta de la API."""

import pytest
from fastapi.testclient import TestClient

from servicio import logica, respaldo
from servicio.main import app


@pytest.fixture(autouse=True)
def estado_de_prueba(monkeypatch):
    monkeypatch.setenv("MODELO", "simulado")
    monkeypatch.setenv("PERMITIR_RESPALDO", "0")
    monkeypatch.delenv("API_KEY", raising=False)
    logica._documentos.clear()
    logica._identificadores.clear()
    yield
    logica._documentos.clear()
    logica._identificadores.clear()


def test_el_modo_de_practica_es_el_predeterminado():
    assert respaldo.elegir_modelo().nombre == "simulado"


def test_pedir_real_sin_permiso_falla_a_la_vista(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    with pytest.raises(respaldo.ModeloNoDisponible, match="falta API_KEY"):
        respaldo.elegir_modelo()


def test_respaldo_solo_si_se_pide_real_y_se_permite(monkeypatch):
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    assert respaldo.elegir_modelo().nombre == "simulado"
    monkeypatch.setenv("MODELO", "real")
    assert respaldo.elegir_modelo().nombre == "respaldo"


def test_una_clave_no_convierte_un_cliente_incompleto_en_real(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("API_KEY", "valor-falso-solo-para-prueba")
    with pytest.raises(respaldo.ModeloNoDisponible, match="todavía no está conectado") as error:
        respaldo.elegir_modelo()
    assert "valor-falso-solo-para-prueba" not in str(error.value)


@pytest.fixture(params=[respaldo.ModeloSimulado, respaldo.ModeloRespaldo, respaldo.ModeloReal],
                ids=["simulado", "respaldo", "real"])
def modelo(request):
    clase = request.param
    if clase is respaldo.ModeloReal:
        motivo = respaldo.ModeloReal.motivo_no_disponible()
        if motivo:
            pytest.skip(f"modelo real no disponible: {motivo}")
    return clase()


def test_contrato_devuelve_texto_y_fuentes(modelo):
    logica._documentos["sesion.md"] = "| Toma | Filtro | Nota |\n|---|---|---|\n| A2 | rojo | ensayo |"
    texto, fuentes = modelo.responder("¿Qué filtro figura en la toma A2?")
    assert "rojo" in texto
    assert fuentes == ["sesion.md"]


def test_contrato_sin_dato_se_abstiene(modelo):
    assert modelo.responder("¿Por qué brilla el Sol?") == (logica.SIN_CONTEXTO, [])


def test_contrato_nombre_visible(modelo):
    assert modelo.nombre in {"simulado", "respaldo", "real"}


def test_salud_y_consulta_sin_respaldo_devuelven_503(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    with TestClient(app, raise_server_exceptions=False) as cliente:
        salud = cliente.get("/salud")
        consulta = cliente.post("/consultas", json={"pregunta": "¿Qué filtro figura en la toma A2?"})
        invalida = cliente.post("/consultas", json={"pregunta": ""})
    assert salud.status_code == 503
    assert salud.json()["modelo_activo"] == "ninguno"
    assert consulta.status_code == 503
    assert consulta.json()["codigo"] == "modelo_no_disponible"
    assert invalida.status_code == 422


def test_salud_declara_respaldo_y_conserva_fuente(monkeypatch):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("PERMITIR_RESPALDO", "1")
    logica._documentos["sesion.md"] = "| Toma | Filtro | Nota |\n|---|---|---|\n| A2 | rojo | ensayo |"
    with TestClient(app) as cliente:
        salud = cliente.get("/salud")
        consulta = cliente.post("/consultas", json={"pregunta": "¿Qué filtro figura en la toma A2?"})
    assert salud.status_code == 200
    assert salud.json()["modelo_activo"] == "respaldo"
    assert consulta.status_code == 200
    assert consulta.json()["fuentes"] == ["sesion.md"]
