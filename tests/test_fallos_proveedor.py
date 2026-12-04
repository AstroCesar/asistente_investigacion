from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from servicio.fallos_proveedor import cuota_diaria, motivo_fallo
from servicio.rag import ProveedorGoogle


class FalloCuota(Exception):
    code = 429
    details = {"error": {"details": [{"violations": [{
        "quotaId": "EmbedContentRequestsPerDayPerUserPerProjectPerModel-FreeTier",
        "quotaMetric": "generativelanguage.googleapis.com/embed_content_free_tier_requests",
    }]}]}}


def test_cuota_diaria_se_distingue_de_un_limite_temporal():
    assert cuota_diaria(FalloCuota())
    temporal = FalloCuota()
    temporal.details = {"error": {"details": [{"violations": [{"quotaId": "RequestsPerMinute"}]}]}}
    assert not cuota_diaria(temporal)
    assert "diaria de embeddings" in motivo_fallo(FalloCuota())
    assert "espera" in motivo_fallo(temporal)


def test_no_espera_ni_reintenta_embeddings_con_cuota_diaria_agotada(monkeypatch):
    import servicio.rag as rag

    proveedor = object.__new__(ProveedorGoogle)
    llamadas = []

    def rechazar(**kwargs):
        llamadas.append(kwargs)
        raise FalloCuota()

    proveedor.modelo_embeddings = "prueba"
    proveedor.types = SimpleNamespace(EmbedContentConfig=lambda **kwargs: kwargs)
    proveedor.cliente = SimpleNamespace(models=SimpleNamespace(embed_content=rechazar))
    proveedor.reservar = lambda cantidad: None
    monkeypatch.setattr(rag.time, "sleep", lambda segundos: pytest.fail("No debe esperar por una cuota diaria"))
    with pytest.raises(FalloCuota):
        proveedor.vectores(["pregunta"])
    assert len(llamadas) == 1


def test_api_explica_la_cuota_sin_exponer_el_error_original(monkeypatch, caplog):
    from servicio import rag
    from servicio.main import app

    def rechazar(pregunta):
        raise FalloCuota("valor-sensible-del-proveedor-no-imprimir")

    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("RAG_HABILITADO", "1")
    monkeypatch.setenv("API_KEY", "clave-falsa-solo-test")
    monkeypatch.setattr(rag, "catalogo", lambda: SimpleNamespace(consultar=rechazar))
    with TestClient(app) as cliente:
        respuesta = cliente.post("/consultas", json={"pregunta": "Una pregunta natural"})
    assert respuesta.status_code == 503
    assert respuesta.json()["codigo"] == "modelo_no_disponible"
    assert "cuota diaria de embeddings" in respuesta.json()["mensaje"]
    assert "catálogo sigue guardado" in respuesta.json()["mensaje"]
    assert "FalloCuota" in caplog.text and "429" in caplog.text
    assert "valor-sensible" not in respuesta.text + caplog.text
    assert "clave-falsa" not in respuesta.text + caplog.text


@pytest.mark.parametrize("codigo, esperado", [(503, "temporalmente"), (403, "permisos"), (429, "limitando")])
def test_causas_del_proveedor_tienen_mensajes_distintos(codigo, esperado):
    error = RuntimeError("no mostrar este mensaje")
    error.code = codigo
    assert esperado in motivo_fallo(error)


def test_error_local_no_se_atribuye_a_cuota(caplog):
    mensaje = motivo_fallo(ValueError("texto-interno-no-imprimir"))
    assert "registro" in mensaje
    assert "cuota" not in mensaje
    assert "texto-interno-no-imprimir" not in mensaje + caplog.text
