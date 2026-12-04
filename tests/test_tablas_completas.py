import pytest

from servicio.rag import Catalogo, Evidencia, SalidaModelo, fragmentar, reunir_tabla


def tabla(n=18, columna="Objeto"):
    return f"| {columna} | Valor |\n|---|---|\n" + "\n".join(f"| Objeto {i:02} | {i} |" for i in range(1, n + 1))


def test_reune_todas_las_filas_aunque_la_busqueda_solo_traiga_ocho(tmp_path):
    vistos = []

    class Proveedor:
        modelo_embeddings = "tablas-test"

        def vectores(self, textos, *, consulta=False):
            return [[1.0] + [0.0] * 767 for _ in textos]

        def generar(self, pregunta, fragmentos):
            vistos.extend(fragmentos)
            return SalidaModelo(respuesta="Lista recibida.", evidencias=[Evidencia(fragmento=1)])

    catalogo = Catalogo(tmp_path, "tablas", Proveedor())
    catalogo.guardar("estudio.md", ("# Muestra\nLista de objetos estudiados.\n\n" + tabla()).encode())
    catalogo.consultar("listame los objetos del estudio")
    completas = [f for f in vistos if f.get("tabla_completa")]
    assert len(completas) == 1
    assert all(f"| Objeto {i:02} |" in completas[0]["texto"] for i in range(1, 19))
    assert completas[0]["texto"].count("| Objeto | Valor |") == 1
    assert "Lista de objetos estudiados." in completas[0]["texto"]


@pytest.mark.parametrize("ordinal", [0, 9, 17])
def test_funciona_desde_cualquier_fila_y_conserva_signos_y_unidades(ordinal):
    trozos = dict(enumerate(fragmentar(tabla().replace("| 18 |", "| -2.12 ± 0.08 dex |"))))
    salida = reunir_tabla(ordinal, trozos)
    assert salida["tabla_completa"]
    assert "-2.12 ± 0.08 dex" in salida["texto"]
    assert "| Objeto 01 |" in salida["texto"] and "| Objeto 18 |" in salida["texto"]


def test_no_atraviesa_un_parrafo_hacia_otra_tabla_con_el_mismo_encabezado():
    trozos = dict(enumerate(fragmentar(tabla(2) + "\n\nOtra muestra independiente.\n\n" + tabla(3))))
    salida = reunir_tabla(0, trozos)
    assert "Objeto 03" not in salida["texto"]
    assert salida["tabla_completa"]


def test_un_limite_de_contexto_no_se_presenta_como_tabla_completa():
    trozos = dict(enumerate(fragmentar(tabla())))
    salida = reunir_tabla(0, trozos, limite=100)
    assert salida["tabla_completa"] is False
    assert salida["texto"] == trozos[0]


def test_no_confunde_las_tablas_reunidas_por_objeto_con_una_lista_completa():
    cuerpo = ("| Cluster Name | FeH |\n|---|---|\n| Ton_2 | -0.73 |\n\n"
              "| Cluster Name | Distancia |\n|---|---|\n| Ton_2 | 6.99 |")
    trozos = dict(enumerate(fragmentar(cuerpo)))
    assert reunir_tabla(0, trozos) is None
