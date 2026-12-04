"""Decisiones de guardado de Chroma con un almacén falso en memoria."""

import pytest

import indexar_corpus as modulo


class EmbeddingsFalsos:
    def __init__(self):
        self.llamadas = 0

    def embed_documents(self, textos):
        self.llamadas += 1
        return [[0.1, 0.2] for _ in textos]


class ColeccionFalsa:
    def __init__(self):
        self.datos = {}
        self.fallar_siguiente_add = False

    def delete(self, ids):
        for identificador in ids:
            self.datos.pop(identificador, None)

    def add(self, ids, documents, metadatas, embeddings):
        if self.fallar_siguiente_add:
            self.fallar_siguiente_add = False
            raise RuntimeError("fallo simulado al guardar")
        for identificador, texto, metadata in zip(ids, documents, metadatas):
            self.datos[identificador] = (texto, metadata or {})


class VectoresFalsos(list):
    def tolist(self):
        return list(self)


class ChromaFalso:
    def __init__(self, **opciones):
        self._collection = ColeccionFalsa()
        self.agregados = 0

    def get(self, ids, include):
        encontrados = [identificador for identificador in ids if identificador in self._collection.datos]
        resultado = {
            "ids": encontrados,
            "documents": [self._collection.datos[identificador][0] for identificador in encontrados],
            "metadatas": [self._collection.datos[identificador][1] for identificador in encontrados],
        }
        if "embeddings" in include:
            resultado["embeddings"] = VectoresFalsos([[0.1, 0.2] for _ in encontrados])
        return resultado

    def add_documents(self, documentos, ids):
        self.agregados += 1
        for identificador, doc in zip(ids, documentos):
            self._collection.datos[identificador] = (doc.page_content, doc.metadata)


@pytest.fixture
def indice_falso(monkeypatch):
    indice = ChromaFalso()
    monkeypatch.setattr(modulo, "Chroma", lambda **opciones: indice)
    return indice


def guardar(texto, metadata, indice_falso, embeddings):
    return modulo.indexar_corpus(
        [texto], "ruta-falsa", metadatas=[metadata], ids=["doc-1"],
        embeddings=embeddings,
    )


def test_documento_nuevo_se_guarda(indice_falso):
    indice = guardar("Dato nuevo", {"fuente": "nota.txt"}, indice_falso, EmbeddingsFalsos())
    assert indice is indice_falso
    assert indice._collection.datos["doc-1"] == ("Dato nuevo", {"fuente": "nota.txt"})


def test_documento_igual_no_se_agrega_de_nuevo(indice_falso):
    embeddings = EmbeddingsFalsos()
    guardar("Dato igual", {"fuente": "nota.txt"}, indice_falso, embeddings)
    guardar("Dato igual", {"fuente": "nota.txt"}, indice_falso, embeddings)
    assert indice_falso.agregados == 1
    assert embeddings.llamadas == 0


def test_cambio_reemplaza_texto_y_metadata_vieja(indice_falso):
    embeddings = EmbeddingsFalsos()
    guardar("Dato viejo", {"fuente": "nota.txt", "viejo": "sí"}, indice_falso, embeddings)
    guardar("Dato nuevo", {"fuente": "nota.txt"}, indice_falso, embeddings)
    assert indice_falso._collection.datos["doc-1"] == ("Dato nuevo", {"fuente": "nota.txt"})
    assert embeddings.llamadas == 1


def test_fallo_al_reemplazar_conserva_registro_anterior(indice_falso):
    embeddings = EmbeddingsFalsos()
    guardar("Dato original", {"fuente": "nota.txt"}, indice_falso, embeddings)
    indice_falso._collection.fallar_siguiente_add = True
    with pytest.raises(SystemExit):
        guardar("Dato corregido", {"fuente": "nota.txt"}, indice_falso, embeddings)
    assert indice_falso._collection.datos["doc-1"] == ("Dato original", {"fuente": "nota.txt"})


def test_contrato_devuelve_indice_o_rechaza_ids_incorrectos(indice_falso):
    embeddings = EmbeddingsFalsos()
    vacio = modulo.indexar_corpus([], "ruta-falsa", ids=[], embeddings=embeddings)
    assert vacio is indice_falso
    with pytest.raises(ValueError, match="ID por cada chunk"):
        modulo.indexar_corpus(["Dato"], "ruta-falsa", ids=[], embeddings=embeddings)
    assert indice_falso._collection.datos == {}
