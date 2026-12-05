import pytest

from servicio.rag import Catalogo


class SoloCarga:
    modelo_embeddings = 'revision-local-test'

    def __init__(self):
        self.llamadas = 0

    def vectores(self, textos, *, consulta=False):
        assert not consulta
        self.llamadas += 1
        return [[1.] + [0.] * 767 for _ in textos]


def test_carga_nueva_prepara_revision_automatica_y_la_conserva(tmp_path):
    p = SoloCarga()
    c = Catalogo(tmp_path, 'ensayo', p)
    contenido = ('# Informe\n## Método\n' + 'La muestra se midió con sensores calibrados. ' * 6 +
                 '\n## Resultados\n' + 'El resultado fue estable durante el ensayo. ' * 6).encode()
    carga = c.guardar('ensayo.md', contenido)
    assert carga['revision_recuperacion']['llamadas_al_proveedor'] == 0
    assert carga['revision_recuperacion']['sondas_ejecutadas'] > 0
    llamadas = p.llamadas
    reabierto = Catalogo(tmp_path, 'ensayo', p)
    assert reabierto.obtener(carga['documento_id'])['revision_recuperacion'] == carga['revision_recuperacion']
    assert p.llamadas == llamadas


def test_un_mapa_alterado_es_una_incidencia_y_no_una_revision_aprobada(tmp_path):
    from servicio.revision_recuperacion import revisar
    from servicio.estructura import leer
    from servicio.rag import reunir_tabla
    e = leer('# Informe\nTexto.')
    e['fragmentos'] = []
    informe = revisar({0: '# Informe\nTexto.'}, e, reunir_tabla)
    assert informe['estado'] == 'revisar'
    assert any('mapa' in i for i in informe['incidencias'])


def test_un_catalogo_no_comparte_su_revision_con_otro(tmp_path):
    p = SoloCarga()
    a, b = Catalogo(tmp_path, 'uno', p), Catalogo(tmp_path, 'dos', p)
    doc = a.guardar('ensayo.md', b'# Informe\nUna observacion.')['documento_id']
    assert b.obtener(doc) is None


def test_revision_no_oculta_una_tabla_mal_formada(tmp_path):
    c = Catalogo(tmp_path, 'ensayo', SoloCarga())
    salida = c.guardar('datos.md', b'# Datos\n| A | B |\n|---|---|\n| 1 | 2 | 3 |')
    assert salida['revision_recuperacion']['estado'] == 'revisar'
    assert any('tabla' in i for i in salida['revision_recuperacion']['incidencias'])


def test_sondas_de_tablas_reconocen_el_apartado_de_las_filas(tmp_path):
    c = Catalogo(tmp_path, 'ensayo', SoloCarga())
    tabla = '| Sensor | Valor |\n|---|---|\n' + ''.join(f'| Sensor_{n} | {n} |\n' for n in range(12))
    texto = '# Medidas\n## Temperaturas\n' + tabla + '\n## Presiones\n' + tabla
    salida = c.guardar('sensores.md', texto.encode())
    revision = salida['revision_recuperacion']
    assert revision['sondas_ejecutadas'] > 0
    assert revision['sondas_localizadas'] == revision['sondas_ejecutadas']


def test_api_incluye_revision_en_la_carga_sin_consultas_al_modelo(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from servicio import rag
    from servicio.main import app
    p = SoloCarga()
    c = Catalogo(tmp_path, 'ensayo', p)
    monkeypatch.setattr(rag, 'catalogo', lambda: c)
    monkeypatch.setenv('API_KEY', 'clave-de-ensayo')
    monkeypatch.setenv('MODELO', 'real')
    monkeypatch.setenv('RAG_HABILITADO', '1')
    with TestClient(app) as cliente:
        respuesta = cliente.post('/documentos', files={'archivo': ('nuevo.md', b'# Nuevo\nUn dato.', 'text/markdown')})
    assert respuesta.status_code == 201
    assert respuesta.json()['revision_recuperacion']['llamadas_al_proveedor'] == 0
    assert respuesta.json()['revision_recuperacion']['version'] == 'revision-local-v3'
    assert p.llamadas == 1
