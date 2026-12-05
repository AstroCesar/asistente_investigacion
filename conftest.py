"""Las pruebas locales no heredan la configuración real del archivo .env."""

import pytest

_entorno = pytest.MonkeyPatch()


def pytest_configure(config):
    _entorno.setenv("PYTHON_DOTENV_DISABLED", "1")
    _entorno.setenv("API_KEY", "")
    _entorno.setenv("MODELO", "simulado")
    _entorno.setenv("PERMITIR_RESPALDO", "0")
    _entorno.setenv("RAG_HABILITADO", "0")
    _entorno.setenv("TRAZAS_HABILITADAS", "0")
    _entorno.setenv("MODEL_RESPUESTA", "")
    _entorno.setenv("RAG_COMPARACION_ASPECTOS", "0")


def pytest_unconfigure(config):
    _entorno.undo()
