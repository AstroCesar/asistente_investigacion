"""Fija lo que decide el ensayo de la demostracion.

Las piezas que pruebo son las que no tocan la red: evaluar un paso,
contar el tiempo y armar el respaldo. Arrancar servicios y pedirles
cosas ya lo cubre el ensayo de verdad, y meterlo aqui haria que las
pruebas dependieran de que Docker y el proveedor esten en pie.

Lo mio, ademas de lo del enunciado: su demostracion mira estados y
nada mas, y a mi eso me dejaba pasar un paso que responde 200 con el
dato de otro documento. Por eso pruebo que una respuesta correcta de
estado pero sin el texto esperado falla, y que el tope de dos
segundos tambien manda. El segundo es el que me importa: en modo real
una respuesta de dos segundos es la senal de que el planificador
desvio la pregunta y contesto sin fuentes.
"""

import json

import ensayo_demo as e


def paso_de_prueba(**cambios):
    base = {
        "id": "PASO-X", "titulo": "Uno de prueba",
        "dices": "Una frase corta de diez palabras para medir el "
        "tiempo que hablo.",
        "servidor": "con_modelo",
        "peticion": {"metodo": "GET", "ruta": "/salud"},
        "estado": 200, "contiene": ['"estado":"ok"'],
    }
    base.update(cambios)
    return base


def test_los_pasos_del_proyecto_estan_completos():
    for paso in e.PASOS:
        for clave in (
            "id", "titulo", "dices", "servidor", "peticion",
            "estado", "contiene",
        ):
            assert clave in paso, f"{paso.get('id')} sin {clave}"
        assert paso["servidor"] in e.PUERTOS, paso["id"]
        assert paso["contiene"], f"{paso['id']} no comprueba el cuerpo"


def test_cada_paso_tiene_su_identificador_y_no_se_repite():
    ids = [p["id"] for p in e.PASOS]
    assert len(ids) == len(set(ids)), ids
    assert all(i.startswith("PASO-") for i in ids), ids


def test_un_paso_que_responde_lo_esperado_pasa():
    ok, evidencia = e.evaluar(
        paso_de_prueba(), 200, '{"estado":"ok"}', 0.2)
    assert ok, evidencia


def test_un_estado_distinto_falla():
    ok, evidencia = e.evaluar(
        paso_de_prueba(), 500, '{"estado":"ok"}', 0.2)
    assert not ok
    assert "500" in evidencia and "200" in evidencia


def test_el_estado_correcto_no_basta_si_falta_el_texto():
    ok, evidencia = e.evaluar(
        paso_de_prueba(), 200, '{"estado":"degradado"}', 0.2)
    assert not ok
    assert "no contiene" in evidencia


def test_una_respuesta_lenta_falla_aunque_el_texto_este():
    ok, evidencia = e.evaluar(
        paso_de_prueba(), 200, '{"estado":"ok"}', 3.5)
    assert not ok
    assert "tope" in evidencia


def test_el_tiempo_cuenta_el_teclado_y_no_solo_lo_que_hablo():
    sin_nada, _ = e.tiempo(0.0, 0.0)
    manos = len(e.PASOS) * e.SEGUNDOS_POR_PASO
    assert sin_nada, "sin hablar nada deberia caber"
    ok, evidencia = e.tiempo(e.MINUTOS_DE_DEMO * 60 - manos + 1, 0.0)
    assert not ok, evidencia
    assert "de teclado" in evidencia


def test_el_tiempo_suma_lo_que_tarda_el_servicio():
    tope = e.MINUTOS_DE_DEMO * 60
    manos = len(e.PASOS) * e.SEGUNDOS_POR_PASO
    holgura = tope - manos - 10
    assert e.tiempo(10.0, holgura - 1)[0]
    ok, evidencia = e.tiempo(10.0, holgura + 2)[0], e.tiempo(
        10.0, holgura + 2)[1]
    assert not ok, evidencia
    assert "de servicio" in evidencia


def test_el_ensayo_del_proyecto_cabe_en_sus_dos_minutos():
    habla = sum(e.segundos_de_habla(p) for p in e.PASOS)
    manos = len(e.PASOS) * e.SEGUNDOS_POR_PASO
    assert habla + manos <= e.MINUTOS_DE_DEMO * 60, (
        f"{habla:.0f} s hablando y {manos} s de teclado ya no caben "
        "sin contar el servicio"
    )


def test_la_huella_cambia_si_cambia_un_resultado():
    unos = [("PASO-1", "Uno", True, "estado 200")]
    otros = [("PASO-1", "Uno", False, "estado 500")]
    assert e.huella(unos) != e.huella(otros)
    assert e.huella(unos) == e.huella(list(unos))


def test_el_respaldo_nombra_cada_paso_y_lo_que_respondio():
    registros = [[200, '{"respuesta":"la de ' + p["id"] + '"}']
                 for p in e.PASOS]
    texto = e.documento(registros)
    for paso, (estado, cuerpo) in zip(e.PASOS, registros):
        assert paso["id"] in texto
        assert paso["titulo"] in texto
        assert paso["dices"] in texto, (
            "el respaldo tiene que traer lo que digo, que es para "
            "ensenarlo si la demo falla en vivo"
        )
        assert paso["peticion"]["ruta"] in texto
        assert cuerpo in texto
        assert f"({estado})" in texto


def test_el_respaldo_no_inventa_pasos_que_no_se_corrieron():
    """Con menos registros que pasos, solo salen los que hay."""
    registros = [[200, "el primero"]]
    texto = e.documento(registros)
    assert e.PASOS[0]["id"] in texto
    assert e.PASOS[-1]["id"] not in texto


def test_los_dos_servidores_usan_puertos_distintos():
    puertos = list(e.PUERTOS.values())
    assert len(puertos) == len(set(puertos)), e.PUERTOS


def test_ningun_paso_lleva_la_clave_escrita():
    texto = json.dumps(e.PASOS, ensure_ascii=False)
    for palabra in ("API_KEY", "AIza", "GEMINI_API_KEY"):
        assert palabra not in texto, palabra
