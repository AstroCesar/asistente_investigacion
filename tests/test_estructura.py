import pytest

from servicio.estructura import leer


def test_separa_bibliografia_y_apendice_sin_contar_lineas_envueltas():
    texto = ('# Artículo\n## Methods\nMedimos.\n## References\n'
             '- Pérez, 2020. Título largo\n  continuación con DOI.\n'
             '- Soto, 2021. Otro trabajo.\n## Appendix\n- No es una referencia.\n')
    e = leer(texto)
    assert e['bibliografia']['cantidad'] == 2
    assert len(e['bibliografia']['entradas']) == 2
    assert 'continuación' in e['bibliografia']['entradas'][0]['texto']
    assert e['secciones'][1]['tipo'] == 'metodos'
    assert e['bibliografia']['entradas'][0]['linea_inicio'] == 5


def test_no_confunde_encabezados_y_tablas_en_codigo_con_estructura_real():
    e = leer('# Paper\n```md\n## References\n- Falsa\n| A | B |\n|---|---|\n```\n## Conclusions\nFin.')
    assert e['bibliografia']['cantidad'] is None
    assert not e['tablas']
    assert [s['titulo'] for s in e['secciones']] == ['Paper', 'Conclusions']


@pytest.mark.parametrize('texto', [
    '# Paper\n## Bibliografía\nPérez (2020). Trabajo.\nSoto (2021). Trabajo.',
    '# Paper\n## References\n- A, 2020. Trabajo.\n[incompleta]',
    '# Paper\n## References\n',
    '# Paper\nSin sección bibliográfica.',
])
def test_bibliografia_ausente_ambigua_o_incompleta_no_se_convierte_en_un_total(texto):
    assert leer(texto)['bibliografia']['cantidad'] is None


def test_referencias_numeradas_y_numero_de_publicaciones_son_cosas_distintas():
    e = leer('# Paper\n## References\n[1] Un artículo de 2022\n[2] Un libro de 2023\n')
    assert e['bibliografia']['cantidad'] == 2


def test_tablas_conservan_columnas_unidades_filas_y_valores_sin_convertirlos():
    e = leer('# Paper\n## Resultados\n| Objeto | Distancia [kpc] |\n|---|---|\n| A | 7.1 ± 0.2 |\n| B | -- |')
    assert e['tablas'][0]['columnas'] == ['Objeto', 'Distancia [kpc]']
    assert e['tablas'][0]['filas'] == [['A', '7.1 ± 0.2'], ['B', '--']]
    assert e['tablas'][0]['linea_inicio'] == 3


def test_frente_bibliografico_no_se_confunde_con_secciones():
    e = leer('---\ntitle: "Ensayo"\nauthors: ["Ana", "Luis"]\nyear: 2025\n---\n# Ensayo\n## Abstract\nTexto.')
    assert e['metadatos']['authors'] == ['Ana', 'Luis']
    assert [s['titulo'] for s in e['secciones']] == ['Ensayo', 'Abstract']
    assert e['secciones'][1]['ruta'] == ['Ensayo', 'Abstract']
