"""Fija como puntua y como decide el verificador del Gate.

Pruebo lo que decide sin ejecutar nada: la suma de los pesos, la
media por fuente, la nota, y sobre todo cuando dice APRUEBA y cuando
no. Correr las veintidos fuentes es cosa del verificador, no de una
prueba, porque la mitad necesita Docker.

Lo mio, ademas de lo del enunciado: su version marca como fallo un
criterio no compensable sin evidencia, y eso convierte una corrida sin
Docker en NO APRUEBA aunque no haya nada roto. Yo distingo omitido de
roto y dejo el resultado en PROVISIONAL. Las dos pruebas que lo fijan
son las que mas me importan de este archivo, porque es mi anadido y
es el que podria romperse en silencio.
"""

import rubrica_gate3 as r
import verificar_gate3 as v


def resultados_perfectos():
    """Toda fuente de la rubrica, cumplida del todo."""
    fuentes = set()
    for c in r.CRITERIOS:
        fuentes.update(c["fuentes"])
    for nc in r.NO_COMPENSABLES:
        fuentes.update(nc["fuentes"])
    return {f: (1, 1) for f in fuentes}


def test_los_pesos_de_la_rubrica_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_cada_criterio_declara_sus_fuentes_y_no_se_repite_el_id():
    ids = [c["id"] for c in r.CRITERIOS]
    assert len(ids) == len(set(ids)), ids
    for c in r.CRITERIOS:
        assert c["fuentes"], f"{c['id']} sin fuentes"
        for f in c["fuentes"]:
            assert f in v.FUENTES, f"{c['id']} cita {f}, que no existe"


def test_las_fuentes_de_los_no_compensables_existen():
    for nc in r.NO_COMPENSABLES:
        for f in nc["fuentes"]:
            assert f in v.FUENTES, f"{nc['id']} cita {f}"


def test_todas_las_rutas_de_ia_estan_en_el_repositorio():
    assert v.rutas_de_ia_que_faltan() == []


def test_no_falta_ningun_entregable():
    assert v.entregables_que_faltan() == []


def test_todo_cumplido_da_cien_puntos():
    filas = v.puntuar(resultados_perfectos())
    puntaje = sum(p for _, p, _ in filas)
    assert round(puntaje, 6) == 100.0


def test_un_criterio_sin_evidencia_no_suma():
    filas = v.puntuar({})
    assert all(p == 0.0 for _, p, _ in filas)
    assert all(ev == "sin evidencia" for _, _, ev in filas)


def test_el_criterio_promedia_sus_fuentes_y_no_las_suma():
    criterio = next(c for c in r.CRITERIOS if len(c["fuentes"]) > 1)
    unas = dict.fromkeys(criterio["fuentes"], (1, 1))
    primera = criterio["fuentes"][0]
    unas[primera] = (0, 1)
    fila = next(
        f for f in v.puntuar(unas) if f[0]["id"] == criterio["id"])
    esperado = criterio["peso"] * (
        len(criterio["fuentes"]) - 1) / len(criterio["fuentes"])
    assert round(fila[1], 6) == round(esperado, 6)


def test_todo_cumplido_aprueba():
    datos = resultados_perfectos()
    fallan = v.no_compensables_que_fallan(datos)
    assert fallan == []
    puntaje = sum(p for _, p, _ in v.puntuar(datos))
    veredicto, _ = v.decidir(puntaje, fallan, [])
    assert veredicto == "APRUEBA"


def test_un_no_compensable_roto_tumba_el_resultado():
    datos = resultados_perfectos()
    nc = next(n for n in r.NO_COMPENSABLES if n["fuentes"])
    datos[nc["fuentes"][0]] = (3, 5)
    fallan = v.no_compensables_que_fallan(datos)
    assert [n["id"] for n, _ in fallan] == [nc["id"]]
    puntaje = sum(p for _, p, _ in v.puntuar(datos))
    veredicto, motivo = v.decidir(puntaje, fallan, [])
    assert veredicto == "NO APRUEBA"
    assert "no compensable" in motivo
    assert puntaje > r.UMBRAL, (
        "y lo tumba teniendo puntaje de sobra, que es el sentido de "
        "que no compense"
    )


def test_una_fuente_omitida_no_cuenta_como_fallo():
    """Mi anadido: lo que no se pudo ejecutar no es lo que falla."""
    datos = resultados_perfectos()
    nc = next(n for n in r.NO_COMPENSABLES if n["fuentes"])
    for f in nc["fuentes"]:
        datos.pop(f)
    assert v.no_compensables_que_fallan(
        datos, omitidas=nc["fuentes"]) == []


def test_una_fuente_ausente_sin_omitir_si_es_un_fallo():
    datos = resultados_perfectos()
    nc = next(n for n in r.NO_COMPENSABLES if n["fuentes"])
    for f in nc["fuentes"]:
        datos.pop(f)
    fallan = v.no_compensables_que_fallan(datos)
    assert [n["id"] for n, _ in fallan] == [nc["id"]]
    assert fallan[0][1] == "sin evidencia"


def test_omitir_comprobaciones_deja_el_resultado_provisional():
    veredicto, motivo = v.decidir(100.0, [], ["stack"])
    assert veredicto == "PROVISIONAL"
    assert "stack" in motivo


def test_el_puntaje_bajo_no_aprueba_aunque_nada_falle():
    veredicto, motivo = v.decidir(r.UMBRAL - 0.1, [], [])
    assert veredicto == "NO APRUEBA"
    assert str(r.UMBRAL) in motivo


def test_la_nota_va_de_uno_a_siete_y_el_umbral_es_un_cuatro():
    assert v.nota(0) == 1.0
    assert round(v.nota(r.UMBRAL), 6) == 4.0
    assert v.nota(100) == 7.0
    assert v.nota(r.UMBRAL - 1) < 4.0 < v.nota(r.UMBRAL + 1)


def test_las_cifras_de_pytest_se_leen_de_su_resumen():
    assert v.cifras_de_pytest("480 passed, 5 skipped") == (480, 480)
    assert v.cifras_de_pytest("478 passed, 2 failed") == (478, 480)
    assert v.cifras_de_pytest("sin cifras") == (0, 0)


def test_los_saltados_de_pytest_no_cuentan_como_fallo():
    cumplidas, total = v.cifras_de_pytest("470 passed, 10 skipped")
    assert cumplidas == total


def test_un_verificador_que_falla_tras_contar_pierde_una():
    salida = "6 de 6 comprobaciones cumplidas"
    assert v.leer_cifras(salida, 0) == (6, 6)
    assert v.leer_cifras(salida, 1) == (6, 7), (
        "si el programa termina mal, su propia cuenta no puede "
        "quedar en pleno"
    )


def test_una_salida_sin_cifras_vale_por_una_sola():
    assert v.leer_cifras("al dia", 0) == (1, 1)
    assert v.leer_cifras("reventado", 1) == (0, 1)


def test_la_causa_recoge_las_lineas_sangradas_del_fallo():
    salida = (
        "PASA  A-1 algo -> bien\n"
        "FALLA A-2 otra cosa -> no cuadra\n"
        "      el detalle de abajo\n"
        "PASA  A-3 mas -> bien\n"
    )
    causa = v.primera_causa(salida, 1)
    assert "no cuadra" in causa
    assert "el detalle de abajo" in causa
    assert "A-3" not in causa


def test_sin_fallos_no_hay_causa():
    assert v.primera_causa("3 de 3 comprobaciones cumplidas", 0) == ""


def test_la_huella_cambia_si_cambia_una_fuente():
    unos = {"readme": (8, 8)}
    otros = {"readme": (7, 8)}
    assert v.huella(unos) != v.huella(otros)


def test_lo_que_confirma_el_evaluador_queda_dicho():
    confirma = v.confirma_el_evaluador()
    assert confirma, "algo tiene que quedar para quien evalua"
    for id_, texto in confirma:
        assert texto.strip(), id_
