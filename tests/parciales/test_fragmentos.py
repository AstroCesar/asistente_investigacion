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


def test_limitacion_lim_01_ninguna_porcion_trae_la_tabla_entera():
    """Fija lo que hoy no hace: ver LIM-01 en docs/limitaciones.md.

    Si alguien cambia la receta para que la tabla entera quepa en un
    fragmento, esta prueba falla y avisa de que hay que actualizar el
    documento, el riesgo R-11 y la decision D-02.
    """
    from servicio.rag import fragmentar

    tabla = (
        "## Observaciones\n\n"
        "| Objeto | Metalicidad | Error |\n"
        "|---|---|---|\n"
        "| NGC_362 | -1.26 | 0.04 |\n"
        "| Ton_2 | -0.70 | 0.08 |\n"
        "| VVV-CL001 | -0.40 | 0.12 |\n"
    )
    objetos = ["NGC_362", "Ton_2", "VVV-CL001"]
    trozos = fragmentar(tabla)
    # Cada objeto llega entero, con sus columnas: por eso preguntar
    # por uno con su nombre funciona.
    for objeto in objetos:
        assert any(objeto in t and "Metalicidad" in t for t in trozos)
    # Y ninguna porcion contiene la tabla completa: por eso contar las
    # filas o buscar el minimo de una columna no funciona.
    assert not any(all(o in t for o in objetos) for t in trozos)
