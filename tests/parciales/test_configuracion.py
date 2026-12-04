"""Configuración de la API, sin leer variables reales del equipo."""

import pytest

from servicio import config


def test_entorno_por_omision(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.entorno() == "desarrollo"


def test_entorno_declarado(monkeypatch):
    monkeypatch.setenv("ENTORNO", "prueba")
    assert config.entorno() == "prueba"


def test_clave_vacia_no_configura_modelo(monkeypatch):
    monkeypatch.setenv("API_KEY", "   ")
    assert config.modelo_configurado() is False


def test_contrato_clave_o_error_sin_filtracion(monkeypatch):
    clave_falsa = "valor-falso-solo-para-pruebas"
    monkeypatch.setenv("API_KEY", clave_falsa)
    assert isinstance(config.modelo_configurado(), bool)
    assert isinstance(config.clave_modelo(), str)
    monkeypatch.delenv("API_KEY")
    assert config.modelo_configurado() is False
    with pytest.raises(config.ConfiguracionIncompleta) as error:
        config.clave_modelo()
    assert "API_KEY" in str(error.value)
    assert clave_falsa not in str(error.value)
