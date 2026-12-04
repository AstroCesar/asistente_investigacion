"""La API arranca sin clave y solo la pide cuando se usa el modelo."""

import pytest
from fastapi.testclient import TestClient

from servicio.config import ConfiguracionIncompleta, clave_modelo
from servicio.main import app


def test_salud_sin_clave(monkeypatch):
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("ENTORNO", raising=False)
    monkeypatch.delenv("MODELO", raising=False)
    monkeypatch.delenv("PERMITIR_RESPALDO", raising=False)
    with TestClient(app) as cliente:
        assert cliente.get("/salud").json() == {
            "estado": "ok", "modelo_activo": "simulado",
            "entorno": "desarrollo", "modelo": "sin clave"
        }
    with pytest.raises(ConfiguracionIncompleta, match="Falta API_KEY"):
        clave_modelo()


def test_salud_con_clave_falsa_no_la_muestra(monkeypatch):
    monkeypatch.setenv("API_KEY", "clave-falsa-para-prueba")
    monkeypatch.setenv("ENTORNO", "prueba")
    monkeypatch.setenv("MODELO", "simulado")
    with TestClient(app) as cliente:
        respuesta = cliente.get("/salud")
    assert respuesta.json() == {
        "estado": "ok", "modelo_activo": "simulado",
        "entorno": "prueba", "modelo": "configurado"
    }
    assert "clave-falsa-para-prueba" not in respuesta.text
