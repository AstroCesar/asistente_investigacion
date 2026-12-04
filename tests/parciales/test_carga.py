"""Carga TXT y Markdown en la memoria temporal de la API."""

import pytest

from servicio import logica


@pytest.fixture(autouse=True)
def memoria_limpia():
    logica._documentos.clear()
    logica._identificadores.clear()
    yield
    logica._documentos.clear()
    logica._identificadores.clear()


def test_carga_texto_utf8_con_acentos():
    carga = logica.guardar_documento("nota.txt", "Observación de prueba".encode("utf-8"))
    assert carga["fuente"] == "nota.txt"
    assert logica._documentos["nota.txt"] == "Observación de prueba"


def test_rechaza_archivo_vacio_sin_guardarlo():
    with pytest.raises(logica.DocumentoInvalido, match="vacío"):
        logica.guardar_documento("vacio.md", b"  \n")
    assert logica.total_documentos() == 0


def test_rechaza_extension_no_admitida():
    with pytest.raises(logica.DocumentoInvalido):
        logica.guardar_documento("nota.pdf", b"texto")


def test_contrato_carga_o_error_sin_efecto_parcial():
    for nombre in ("nota.txt", "nota.md"):
        carga = logica.guardar_documento(nombre, b"Dato de practica")
        assert set(carga) == {"documento_id", "fuente", "estado", "fragmentos_indexados"}
        assert isinstance(carga["documento_id"], str)
        assert carga["documento_id"].startswith("DOC-")
        assert isinstance(carga["fuente"], str)
        assert isinstance(carga["estado"], str)
        assert isinstance(carga["fragmentos_indexados"], int)
    antes = logica.total_documentos()
    with pytest.raises(logica.DocumentoInvalido):
        logica.guardar_documento("roto.txt", b"\xff")
    assert logica.total_documentos() == antes
