"""Pruebas de las funciones del registro de transferencia.

Las cinco del enunciado y dos mias: que una pasada sin cronometrar no
falle por tiempo, que es como estan todas las de este registro, y que
una observacion que apunta a una pasada que no existe se nombre.
"""

import registrar_transferencia as reg
import transferencia as t

BUENA = {"llego_a_respuesta": True, "minutos": 30,
         "preguntas_al_autor": 0}


def primera(causa):
    return next(o for o in t.OBSERVACIONES if o["causa"] == causa)


def test_la_meta_exige_llegar_a_tiempo_y_sin_preguntas():
    assert reg.cumple(BUENA)
    assert not reg.cumple({**BUENA, "minutos": 31})
    assert not reg.cumple({**BUENA, "preguntas_al_autor": 1})
    assert not reg.cumple({**BUENA, "llego_a_respuesta": False})


def test_una_pasada_sin_cronometrar_no_falla_por_tiempo():
    """Ninguna de mis lecturas tuvo cronometro; la meta lo admite."""
    assert reg.cumple({**BUENA, "minutos": None})


def test_una_pasada_con_hallazgos_abiertos_no_cumple(monkeypatch):
    observacion = dict(primera("documentacion"), pasada=99)
    monkeypatch.setattr(t, "OBSERVACIONES", [observacion])
    assert not reg.cumple({**BUENA, "minutos": None, "numero": 99})


def test_las_preguntas_de_cada_pasada_coinciden():
    import verificar_transferencia as v
    ok, _ = v.preguntas_coherentes()
    assert ok


def test_una_pregunta_de_mas_se_detecta(monkeypatch):
    import verificar_transferencia as v
    pasadas = [dict(t.PASADAS[0], preguntas_al_autor=5)] + t.PASADAS[1:]
    monkeypatch.setattr(t, "PASADAS", pasadas)
    ok, evidencia = v.preguntas_coherentes()
    assert not ok
    assert "pasada 1" in evidencia


def test_un_producto_sin_limitacion_no_pasa(monkeypatch):
    import verificar_transferencia as v
    malo = dict(primera("producto"), ref="pendiente")
    monkeypatch.setattr(t, "OBSERVACIONES", [malo])
    ok, evidencia = v.productos_declarados()
    assert not ok
    assert malo["id"] in evidencia


def test_una_observacion_de_una_pasada_inexistente_se_nombra(monkeypatch):
    import verificar_transferencia as v
    suelta = dict(t.OBSERVACIONES[0], pasada=99)
    monkeypatch.setattr(t, "OBSERVACIONES", [suelta])
    ok, evidencia = v.estructura()
    assert not ok
    assert "pasada 99 no existe" in evidencia


def test_la_huella_cambia_si_cambia_una_observacion(monkeypatch):
    antes = reg.huella()
    cambiada = [dict(t.OBSERVACIONES[0], que_paso="otra cosa")]
    monkeypatch.setattr(t, "OBSERVACIONES", cambiada)
    assert reg.huella() != antes
