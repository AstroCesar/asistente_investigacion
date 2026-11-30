"""La tabla de casos, ejecutada sin servidor ni red."""

import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio import logica
from servicio.main import app


@pytest.fixture
def cliente():
    # Cada caso empieza sin archivos heredados de otra prueba.
    logica._documentos.clear()
    logica._identificadores.clear()
    with TestClient(app, raise_server_exceptions=False) as prueba:
        yield prueba
    logica._documentos.clear()
    logica._identificadores.clear()


@pytest.mark.parametrize("caso", CASOS, ids=[caso["id"] for caso in CASOS])
def test_caso(cliente, caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    fragmentos = [caso["contiene"]]
    if "tambien_contiene" in caso:
        fragmentos.append(caso["tambien_contiene"])
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con {fragmentos!r}, "
        f"obtenido {estado}: {cuerpo[:120]}"
    )
