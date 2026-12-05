from servicio.recuperacion import (extraer_siglas, claves_consulta, puntuar_palabras,
                                   seleccionar_diverso, combinar, presupuestos)


def unidad(id_, seccion, texto, ordinal, tabla=False):
    return {"id": id_, "documento_id": "doc", "fuente": "ensayo.md", "titulo": "Ensayo",
            "ordinal": ordinal, "seccion": seccion, "texto": texto, "es_tabla": tabla}


def test_siglas_derivan_de_definiciones_y_no_de_una_lista_del_catalogo():
    siglas = extraer_siglas('Se mide biological oxygen demand (BOD). También dissolved oxygen [DO].')
    assert siglas == {'bod': 'biological oxygen demand', 'do': 'dissolved oxygen'}
    assert 'bod' in claves_consulta('biological oxygen demand values', siglas)
    assert 'do' in claves_consulta('dissolved oxygen', siglas)


def test_sigla_con_dos_sentidos_se_descarta():
    assert 'hp' not in extraer_siglas('Usamos heat pump (HP). Medimos hydrostatic pressure (HP).')


def test_una_sigla_de_un_documento_no_se_aplica_a_otro():
    a = unidad('a', 'uno', 'HP', 0)
    b = unidad('b', 'dos', 'HP', 0)
    a.update(documento_id='a', siglas={'hp': 'heat pump'})
    b.update(documento_id='b', siglas={'hp': 'hydrostatic pressure'})
    p = puntuar_palabras([a, b], ['heat pump'])
    assert p['a'] > p['b']


def test_seleccion_reserva_apartados_distintos_sin_llenarse_con_el_primero():
    orden = [unidad('a', 'inicio', 'Un resultado.', 0), unidad('b', 'inicio', 'Otro resultado.', 2),
             unidad('c', 'discusion', 'Una limitación.', 10), unidad('d', 'final', 'Una excepción.', 20)]
    assert [u['id'] for u in seleccionar_diverso(orden, 3)] == ['a', 'c', 'd']


def test_deduplica_texto_identico_sin_borrar_diferencias_cientificas():
    orden = [unidad('a', 'uno', 'No se detectó una relación.', 0),
             unidad('b', 'uno', 'No se detectó una relación.', 3),
             unidad('c', 'uno', 'Se detectó una relación.', 6)]
    assert [u['id'] for u in seleccionar_diverso(orden, 3)] == ['a', 'c']


def test_valores_distintos_de_tablas_no_se_descartan_por_ser_parecidos():
    orden = [unidad('a', 'uno', '| A | -0.7 |', 0, True), unidad('b', 'uno', '| A | -0.6 |', 1, True)]
    assert len(seleccionar_diverso(orden, 2)) == 2


def test_reformular_no_multiplica_el_peso_del_canal_semantico():
    opciones = [unidad('a', 'uno', 'Texto general.', 0), unidad('b', 'dos', 'Temperatura medida.', 10)]
    uno = combinar(opciones, [['a', 'b']], ['temperatura'], limite_por_fuente=1)
    tres = combinar(opciones, [['a', 'b']] * 3, ['temperatura'], limite_por_fuente=1)
    assert [u['id'] for u in uno] == [u['id'] for u in tres]


def test_prioridad_redistribuye_sin_eliminar_fuentes_ni_aumentar_presupuesto():
    cupos = presupuestos(['a', 'b', 'c', 'd'], 5, {'a', 'inventado'})
    assert cupos == {'a': 11, 'b': 3, 'c': 3, 'd': 3}
    assert sum(cupos.values()) == 20 and min(cupos.values()) >= 1


def test_presupuesto_no_crece_con_un_solo_sitio_por_fuente():
    for cantidad in (2, 4, 10, 20):
        documentos = [str(n) for n in range(cantidad)]
        cupos = presupuestos(documentos, 1, {'0'})
        assert sum(cupos.values()) == cantidad
        assert set(cupos.values()) == {1}


def test_no_se_pierde_un_apartado_que_comparte_fragmento_con_el_resumen():
    a = unidad('a', 'resumen', 'Resumen y resultado nuevo.', 0)
    a['secciones_contenidas'] = ['resumen', 'resultados']
    seleccion = combinar([a], [['a']], ['resultado'], secciones_cubiertas={'doc': {'resumen'}})
    assert [u['id'] for u in seleccion] == ['a']


def test_encabezado_corto_sin_prosa_tambien_conserva_su_ubicacion():
    from servicio.estructura import leer
    from servicio.recuperacion import anotar_secciones
    e = leer('# Datos\n## Edades\n| A | Edad |\n|---|---|\n| X | 9 |')
    e['fragmentos'] = [[]]
    u = unidad('a', None, '## Edades', 0)
    anotar_secciones([u], e)
    assert u['seccion_titulo'] == 'Edades'
