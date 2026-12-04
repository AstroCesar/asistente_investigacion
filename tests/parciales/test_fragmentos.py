"""Corte de textos del RAG con datos locales de prueba."""

from indexar_corpus import preparar_chunks


def test_texto_largo_se_divide_con_solapamiento():
    texto = "A" * 12 + "B" * 12
    chunks = preparar_chunks([texto], chunk_size=12, chunk_overlap=4)
    assert len(chunks) > 1
    assert chunks[0].page_content[-4:] == chunks[1].page_content[:4]


def test_lista_vacia_no_crea_fragmentos():
    assert preparar_chunks([]) == []


def test_metadatos_se_conservan_en_cada_fragmento():
    chunks = preparar_chunks(["A" * 30], chunk_size=12, chunk_overlap=4,
                             metadatas=[{"fuente": "nota.txt"}])
    assert len(chunks) > 1
    assert all(chunk.metadata["fuente"] == "nota.txt" for chunk in chunks)


def test_contrato_cada_fragmento_tiene_texto_y_metadatos():
    for corpus in ([], ["Texto corto"], ["A" * 30]):
        chunks = preparar_chunks(corpus, chunk_size=12, chunk_overlap=4,
                                 metadatas=[{"fuente": "nota.txt"} for _ in corpus])
        assert isinstance(chunks, list)
        for chunk in chunks:
            assert isinstance(chunk.page_content, str) and chunk.page_content
            assert isinstance(chunk.metadata, dict)
            assert isinstance(chunk.metadata.get("fuente"), str)
