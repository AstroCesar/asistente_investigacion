"""Orquestador del Gate 2 con índice, embeddings y modelo falsos."""

from types import SimpleNamespace

import pytest
from langchain_core.documents import Document

import servicio_rag


@pytest.fixture(autouse=True)
def piezas_vecinas_dobladas(monkeypatch):
    """Esta prueba mira el orden y las decisiones del orquestador."""
    monkeypatch.setattr(servicio_rag, "leer_prompt_activo", lambda: "Usa solo el contexto.")
    monkeypatch.setattr(servicio_rag, "filtrar_documentos_sospechosos",
                        lambda docs: (docs, []))
    monkeypatch.setattr(servicio_rag, "formatear_contexto",
                        lambda docs, incluir_fuente: ("Contexto de prueba", {1: docs[0].metadata["fuente"]}))
    monkeypatch.setattr(servicio_rag, "texto_respuesta", lambda contenido: contenido)
    monkeypatch.setattr(servicio_rag, "citar_respuesta",
                        lambda texto, citas: (texto, list(citas.values())) if "[1]" in texto else None)


class EmbeddingsFalsos:
    def embed_query(self, pregunta):
        return [0.1, 0.2]


class IndiceFalso:
    def __init__(self, documentos):
        self.documentos = documentos

    def similarity_search_by_vector(self, vector, k):
        return self.documentos[:k]


class ModeloFalso:
    def __init__(self, texto):
        self.texto = texto
        self.llamadas = 0
        self.mensajes = None

    def invoke(self, mensajes):
        self.llamadas += 1
        self.mensajes = mensajes
        return SimpleNamespace(content=self.texto, usage_metadata=None)


def test_respuesta_citada_con_fuente_del_indice():
    doc = Document(page_content="La sesión usa filtro rojo.", metadata={"fuente": "sesion.md"})
    modelo = ModeloFalso("El filtro es rojo [1].")
    salida = servicio_rag.responder("¿Qué filtro se usó?", IndiceFalso([doc]),
                                    EmbeddingsFalsos(), modelo)
    assert "rojo" in salida["respuesta"]
    assert salida["fuentes"] == ["sesion.md"]
    assert modelo.llamadas == 1
    assert "¿Qué filtro se usó?" in modelo.mensajes[1].content
    assert "Contexto de prueba" in modelo.mensajes[1].content


def test_sin_fragmentos_no_llama_al_modelo():
    modelo = ModeloFalso("Dato [1]")
    salida = servicio_rag.responder("¿Cuál es el dato?", IndiceFalso([]),
                                    EmbeddingsFalsos(), modelo)
    assert salida["respuesta"] == servicio_rag.SIN_CONTEXTO
    assert salida["fuentes"] == []
    assert modelo.llamadas == 0


def test_fragmento_sin_fuente_no_autoriza_respuesta():
    doc = Document(page_content="Dato sin procedencia", metadata={})
    modelo = ModeloFalso("Dato [1]")
    salida = servicio_rag.responder("¿Cuál es el dato?", IndiceFalso([doc]),
                                    EmbeddingsFalsos(), modelo)
    assert salida["fuentes"] == []
    assert modelo.llamadas == 0


def test_contrato_diccionario_en_respuesta_y_abstencion():
    doc = Document(page_content="Dato de práctica", metadata={"fuente": "nota.txt"})
    for documentos, texto in (([], ""), ([doc], "Dato [1]"), ([doc], "Sin cita")):
        salida = servicio_rag.responder("¿Cuál es el dato?", IndiceFalso(documentos),
                                        EmbeddingsFalsos(), ModeloFalso(texto))
        assert isinstance(salida, dict)
        assert {"respuesta", "fuentes", "trace_id", "auditoria", "tiempos_ms", "tokens",
                "costo_estimado_usd"} <= set(salida)
        assert isinstance(salida["respuesta"], str) and salida["respuesta"]
        assert isinstance(salida["fuentes"], list)
        assert all(isinstance(fuente, str) for fuente in salida["fuentes"])
        assert isinstance(salida["auditoria"], list)
        assert isinstance(salida["tiempos_ms"], dict)
        if not salida["fuentes"]:
            assert salida["respuesta"] == servicio_rag.SIN_CONTEXTO
