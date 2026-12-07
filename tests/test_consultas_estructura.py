import pytest

from servicio.rag import Catalogo, Evidencia, PlanConsulta, SalidaModelo


class Proveedor:
    modelo_embeddings = 'estructura-test'

    def __init__(self):
        self.plan = PlanConsulta(accion='estructura', operacion='contar', elemento='referencias')
        self.vectores_llamadas = 0
        self.generaciones = []

    def preparar_busqueda(self, pregunta, **kwargs):
        return self.plan

    def vectores(self, textos, *, consulta=False):
        assert not consulta, 'La consulta estructurada no necesita embeddings'
        self.vectores_llamadas += 1
        return [[1.] + [0.] * 767 for _ in textos]

    def generar(self, pregunta, fragmentos):
        self.generaciones.append(fragmentos)
        return SalidaModelo(respuesta='Conclusiones comparadas.', evidencias=[Evidencia(fragmento=1)])


def paper(referencias='- Ana, 2020. Estudio.\n- Luis, 2021. Estudio.'):
    return ('---\ntitle: "Estudio"\nyear: 2025\ndoi: "10.0/ejemplo"\n---\n'
            '# Estudio\n## Conclusions\nEl dato medido es 18.\n## References\n'+referencias).encode()


def test_contar_referencias_no_genera_una_respuesta_ni_recalcula_embeddings(tmp_path):
    p = Proveedor()
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('paper.md', paper())
    salida = c.consultar('cuantas citas bibliograficas trae el articulo?')
    assert '2 referencias' in salida['respuesta']
    assert len(p.generaciones) == 0
    assert p.vectores_llamadas == 1
    assert salida['evidencias'][0]['cantidad'] == 2
    assert salida['evidencias'][0]['secciones'][0]['titulo'] == 'References'


def test_estructura_persiste_y_sigue_la_version_activa_del_documento(tmp_path):
    c = Catalogo(tmp_path, 'ensayo', Proveedor())
    id_ = c.guardar('paper.md', paper())['documento_id']
    anterior = c.activos[id_]
    c.guardar('paper.md', paper('- Una referencia, 2024.'))
    reabierto = Catalogo(tmp_path, 'ensayo', Proveedor())
    assert reabierto.activos[id_] != anterior
    assert '1 referencia' in reabierto.consultar('¿Cuántas referencias?')['respuesta']
    assert reabierto.leer_estructura(id_)['huella'] == reabierto.activos[id_]


def test_carga_identica_prepara_estructura_antigua_sin_volver_a_calcular_vectores(tmp_path):
    p = Proveedor()
    c = Catalogo(tmp_path, 'ensayo', p)
    id_ = c.guardar('paper.md', paper())['documento_id']
    for ruta in c.directorio_estructuras.glob('*.json'):
        ruta.unlink()
    nuevo = Catalogo(tmp_path, 'ensayo', p)
    assert nuevo.leer_estructura(id_) is None
    nuevo.guardar('paper.md', paper())
    assert p.vectores_llamadas == 1
    assert nuevo.leer_estructura(id_)['bibliografia']['cantidad'] == 2


def test_bibliografia_no_identificada_no_da_cero_ni_fuentes_inventadas(tmp_path):
    c = Catalogo(tmp_path, 'ensayo', Proveedor())
    c.guardar('paper.md', paper('Bibliografía no delimitada.'))
    salida = c.consultar('Cantidad de bibliografía')
    assert 'no hay un conteo fiable' in salida['respuesta']
    assert '0 referencias' not in salida['respuesta']


def test_leer_seccion_entrega_contenido_completo_y_ubicacion(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', elemento='secciones', operacion='leer', secciones=['conclusiones'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('paper.md', paper())
    salida = c.consultar('Resume las conclusiones')
    assert len(p.generaciones) == 1
    assert 'El dato medido es 18.' in p.generaciones[0][0]['texto']
    assert '- Ana' not in p.generaciones[0][0]['texto']
    assert salida['evidencias'][0]['secciones'][0]['titulo'] == 'Conclusions'


def test_una_seccion_ausente_no_se_sustituye_por_otra_para_poder_responder(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', elemento='secciones', operacion='leer', secciones=['métodos secretos'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('paper.md', paper())
    salida = c.consultar('¿Qué dicen los métodos secretos?')
    assert not p.generaciones
    assert not salida['fuentes']


def test_listado_parcial_declara_su_limite(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', elemento='referencias', operacion='listar', limite=1)
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('paper.md', paper())
    assert 'Mostrando 1 de 2' in c.consultar('Dame las referencias')['respuesta']


def test_encabezados_de_tabla_se_consultan_sin_enviar_todas_las_filas(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', elemento='tablas', operacion='leer', vista='resumen', secciones=['Medidas'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('tabla.md', b'# Catalogo\n## Medidas\n| Objeto | Edad [Gyr] |\n|---|---|\n| Objeto_secreto | 7.1 |')
    salida = c.consultar('Que columnas tiene Medidas?')
    cuerpo = salida['respuesta']
    assert not p.generaciones
    assert 'Edad [Gyr]' in cuerpo
    assert 'Objeto_secreto' not in cuerpo


def test_titulo_de_tabla_puede_identificar_documento_aunque_no_este_en_su_nombre(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', tema='Edades medidas', elemento='tablas',
                         operacion='leer', vista='resumen', secciones=['Edades medidas'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('catalogo.md', b'# Catalogo\n## Edades medidas\n| Nombre | Edad [Gyr] |\n|---|---|\n| A | 7 |')
    salida = c.consultar('Que columnas tiene la tabla Edades medidas?')
    assert not p.generaciones
    assert salida['fuentes'] == ['catalogo.md']
    assert 'Edad [Gyr]' in salida['respuesta']


@pytest.mark.parametrize('tipo', ['documento', 'tabla', 'todos'])
def test_una_fila_identifica_la_tabla_dentro_de_un_documento(tmp_path, tipo):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', tema='Sensor Y7', tipo_documento=tipo,
                         elemento='tablas', operacion='leer', vista='completa',
                         secciones=['Medidas'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('informe.md', b'# Informe\n## Medidas\n| Sensor | Valor |\n|---|---|\n| Y7 | 23 |')
    salida = c.consultar('Que valor tiene el sensor Y7?')
    assert len(p.generaciones) == 1
    assert '| Y7 | 23 |' in p.generaciones[0][0]['texto']
    assert salida['fuentes'] == ['informe.md']
    assert p.vectores_llamadas == 1


def test_una_fila_ausente_no_se_reemplaza_por_otra_tabla(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', tema='Y8', tipo_documento='tabla',
                         elemento='tablas', operacion='leer', vista='completa')
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('informe.md', b'# Informe\n## Medidas\n| Sensor | Valor |\n|---|---|\n| Y7 | 23 |')
    salida = c.consultar('Que valor tiene el sensor Y8?')
    assert not p.generaciones
    assert not salida['fuentes']


def test_comparacion_no_oculta_que_falta_una_seccion_en_otro_archivo(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', elemento='secciones', operacion='comparar', secciones=['conclusiones'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('uno.md', paper())
    c.guardar('dos.md', b'# Estudio dos\n## Methods\nProcedimiento.')
    salida = c.consultar('Compara conclusiones de los dos')
    assert not p.generaciones
    assert not salida['fuentes']


def test_estructura_corrupta_se_declara_no_preparada_sin_romper_el_catalogo(tmp_path):
    p = Proveedor()
    c = Catalogo(tmp_path, 'ensayo', p)
    id_ = c.guardar('paper.md', paper())['documento_id']
    next(c.directorio_estructuras.glob('*.json')).write_text('{roto', encoding='utf-8')
    nuevo = Catalogo(tmp_path, 'ensayo', p)
    assert nuevo.obtener(id_)
    assert nuevo.leer_estructura(id_) is None
    assert 'estructura aún no está preparada' in nuevo.consultar('cuantas referencias?')['respuesta']


def test_leer_apartado_padre_incluye_subapartados_y_no_el_siguiente_apartado(tmp_path):
    p = Proveedor()
    p.plan = PlanConsulta(accion='estructura', elemento='secciones', operacion='leer', secciones=['metodos'])
    c = Catalogo(tmp_path, 'ensayo', p)
    c.guardar('paper.md', ('# Estudio\n## Methods\n### Imaging\nExposición de 20 s.\n'
                           '### Sampling\nSe eligieron seis objetos.\n## Results\nEl resultado es 9.').encode())
    c.consultar('Lee los métodos')
    texto = p.generaciones[0][0]['texto']
    assert 'Exposición de 20 s.' in texto and 'Se eligieron seis objetos.' in texto
    assert 'El resultado es 9.' not in texto
