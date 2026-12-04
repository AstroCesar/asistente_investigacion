"""El contexto y su mapa de citas, sin consultar un índice."""

from langchain_core.documents import Document

from recuperacion import formatear_contexto


def test_contexto_numera_dos_fragmentos():
    docs = [
        Document(page_content="Primer dato", metadata={"fuente": "uno.txt"}),
        Document(page_content="Segundo dato", metadata={"fuente": "dos.md"}),
    ]
    contexto, citas = formatear_contexto(docs, incluir_fuente=True)
    assert "[1] (fuente: uno.txt) Primer dato" in contexto
    assert "[2] (fuente: dos.md) Segundo dato" in contexto
    assert citas == {1: "uno.txt", 2: "dos.md"}


def test_contexto_vacio_no_inventa_fuentes():
    assert formatear_contexto([], incluir_fuente=True) == ("", {})


def test_sin_fuente_visible_el_mapa_se_conserva():
    doc = Document(page_content="Dato", metadata={"fuente": "nota.txt"})
    contexto, citas = formatear_contexto([doc], incluir_fuente=False)
    assert contexto == "[1] Dato"
    assert citas == {1: "nota.txt"}


def test_contrato_contexto_y_mapa_en_ramas_vacia_y_con_datos():
    doc = Document(page_content="Dato", metadata={"fuente": "nota.txt"})
    for docs in ([], [doc]):
        contexto, citas = formatear_contexto(docs, incluir_fuente=True)
        assert isinstance(contexto, str)
        assert isinstance(citas, dict)
        assert all(isinstance(numero, int) and numero > 0 for numero in citas)
        assert all(isinstance(fuente, str) and fuente for fuente in citas.values())
        assert len(citas) == len(docs)
