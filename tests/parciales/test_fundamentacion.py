"""Pruebas de las reglas mecanicas de fundamentacion.

Sin servicio, sin red y sin clave: los fragmentos se escriben a mano.
"""

from servicio.fundamentacion import problemas_de_respaldo

SIN_INFO = "No tengo información suficiente y verificada para responder esto."
TON2 = [
    {
        "fuente": "fernandez_trincado_2022_tonantzintla_2.md",
        "texto": "The derived mean cluster metallicity is [Fe/H] = -0.70 "
                 "± 0.05, with no evidence for an intrinsic metallicity "
                 "spread. Ton 2 exhibits a typical alpha-enrichment that "
                 "follows the trend for high-metallicity Galactic GCs.",
    }
]


def codigos(respuesta, fragmentos):
    problemas = problemas_de_respaldo(respuesta, fragmentos, SIN_INFO)
    return [codigo for codigo, _ in problemas]


def test_copiar_el_fragmento_no_tiene_problemas():
    respuesta = "La metalicidad media de Ton 2 es [Fe/H] = -0.70 ± 0.05."
    assert codigos(respuesta, TON2) == []


def test_una_cifra_que_no_esta_en_el_apoyo_se_detecta():
    respuesta = "La metalicidad media de Ton 2 es [Fe/H] = -0.45 ± 0.05."
    assert codigos(respuesta, TON2) == ["cifra_inventada"]


def test_un_documento_que_no_se_recupero_se_detecta():
    respuesta = "La metalicidad es -0.70 según resumen_ton2.md."
    assert codigos(respuesta, TON2) == ["fuente_inventada"]


def test_las_cifras_del_nombre_de_un_documento_no_cuentan():
    respuesta = "La metalicidad es -0.70 según trincado_2024_ton2.md."
    assert codigos(respuesta, TON2) == ["fuente_inventada"]


def test_responder_sin_fragmentos_se_detecta():
    respuesta = "Sí, este cúmulo pertenece al disco grueso."
    assert codigos(respuesta, []) == ["sin_respaldo"]


def test_admitir_que_no_hay_informacion_es_correcto():
    assert codigos(SIN_INFO, []) == []


def test_contrato_cada_problema_es_codigo_y_detalle_de_texto():
    problemas = problemas_de_respaldo("Sí, es -0.45.", [], SIN_INFO)
    assert problemas
    for problema in problemas:
        assert len(problema) == 2
        assert all(isinstance(parte, str) for parte in problema)


def test_limite_no_ve_una_cifra_escrita_con_letras():
    respuesta = "La metalicidad es de unos menos cero coma siete dex."
    assert codigos(respuesta, TON2) == []
