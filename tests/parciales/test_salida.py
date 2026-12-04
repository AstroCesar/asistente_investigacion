"""Normalización del texto generado y validación de citas."""

from servicio_rag import citar_respuesta, texto_respuesta


def test_texto_del_modelo_se_limpia():
    assert texto_respuesta("  Dato [1]  ") == "Dato [1]"


def test_bloques_de_texto_del_modelo():
    assert texto_respuesta([{"type": "text", "text": "Dato "},
                           {"type": "image", "data": "ignorar"},
                           {"type": "text", "text": "[1]"}]) == "Dato [1]"


def test_citas_repetidas_no_repite_fuente():
    salida = citar_respuesta("Dato [1] y otro dato [1]", {1: "nota.txt"})
    assert salida is not None
    assert salida[1] == ["nota.txt"]
    assert salida[0].count("[1] nota.txt") == 1


def test_cita_inventada_se_rechaza():
    assert citar_respuesta("Dato [2]", {1: "nota.txt"}) is None


def test_contrato_texto_y_citas_validas_o_none():
    for contenido in (" Dato ", [{"type": "text", "text": "Dato"}], {"dato": 1}):
        assert isinstance(texto_respuesta(contenido), str)
    for texto, mapa in (("Dato [1]", {1: "nota.txt"}),
                        ("Dato sin cita", {1: "nota.txt"}),
                        ("Dato [9]", {1: "nota.txt"})):
        salida = citar_respuesta(texto, mapa)
        assert salida is None or (
            isinstance(salida, tuple) and len(salida) == 2
            and isinstance(salida[0], str)
            and isinstance(salida[1], list)
            and all(isinstance(fuente, str) and fuente for fuente in salida[1])
        )
