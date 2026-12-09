"""El verificador no toca el catálogo real y detecta endpoints rotos."""

import os

import verificar_servicio
from servicio import logica, respaldo


def test_corrida_repetible_conserva_memoria_y_entorno(monkeypatch, capsys):
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("API_KEY", "valor-falso-para-prueba")
    monkeypatch.setenv("RAG_HABILITADO", "1")
    monkeypatch.setenv("TRAZAS_HABILITADAS", "1")
    documentos = {"previo.txt": "Texto anterior a la comprobación."}
    identificadores = {"DOC-123456789abc": "previo.txt"}
    monkeypatch.setattr(logica, "_documentos", documentos)
    monkeypatch.setattr(logica, "_identificadores", identificadores)
    entorno_anterior = dict(os.environ)

    def no_usar_proveedor():
        raise AssertionError("El verificador aislado intentó usar el modo real.")

    monkeypatch.setattr(respaldo.ModeloReal, "motivo_no_disponible", no_usar_proveedor)
    for _ in range(2):
        assert verificar_servicio.ejecutar()
        assert dict(os.environ) == entorno_anterior
        assert logica._documentos is documentos
        assert logica._identificadores is identificadores
        assert documentos == {"previo.txt": "Texto anterior a la comprobación."}
        assert identificadores == {"DOC-123456789abc": "previo.txt"}
    assert capsys.readouterr().out.count("21 de 21 comprobaciones cumplidas") == 2


def test_detecta_que_falta_el_endpoint_de_consultas(monkeypatch, capsys):
    rutas = [r for r in verificar_servicio.app.router.routes if getattr(r, "path", "") != "/consultas"]
    monkeypatch.setattr(verificar_servicio.app.router, "routes", rutas)
    monkeypatch.setattr(verificar_servicio.app, "openapi_schema", None)

    assert not verificar_servicio.ejecutar()
    salida = capsys.readouterr().out
    assert "FALLA DOC-01" in salida
    assert "FALLA CA-01" in salida


def test_detecta_respuesta_incorrecta_aunque_sea_http_200(monkeypatch, capsys):
    monkeypatch.setattr(logica, "responder", lambda pregunta: ("Respuesta incorrecta.", []))

    assert not verificar_servicio.ejecutar()
    salida = capsys.readouterr().out
    assert "FALLA DEMO-01" in salida
    assert "FALLA DEMO-04" in salida
