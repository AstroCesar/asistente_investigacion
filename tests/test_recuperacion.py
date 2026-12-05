from servicio.recuperacion import elegir_fuentes, unidades_documento, combinar, puntuar_palabras
from servicio.rag import reunir_tabla, fragmentar


DOCS = [
    {"documento_id": "a", "fuente": "estudio_2022.md", "anio": "2022"},
    {"documento_id": "b", "fuente": "estudio_2025.md", "anio": "2025"},
    {"documento_id": "c", "fuente": "observaciones.md", "anio": ""},
]


def test_un_archivo_mencionado_no_anula_los_papers_de_la_comparacion():
    assert elegir_fuentes("Compara el paper de 2022, el de 2025 y observaciones.md", DOCS) == {"a", "b", "c"}


def test_una_restriccion_exclusiva_no_importa_otras_fuentes():
    assert elegir_fuentes("Usando únicamente observaciones.md, dame la edad", DOCS,
                         ["estudio_2022.md"]) == {"c"}


def test_menciones_parciales_conservan_las_otras_fuentes_del_plan():
    assert elegir_fuentes("Compara observaciones.md con el estudio anterior", DOCS,
                         ["observaciones.md", "estudio_2022.md"]) == {"a", "c"}
    assert elegir_fuentes("Compara el paper de 2025 con el anterior", DOCS,
                         ["estudio_2025.md", "estudio_2022.md"]) == {"a", "b"}


def test_solo_dentro_de_un_subconjunto_no_es_una_restriccion_global():
    assert elegir_fuentes("Compara datos que aparecen solo en observaciones.md con el trabajo de 2025", DOCS,
                         ["observaciones.md", "estudio_2025.md"]) == {"b", "c"}


def test_una_lista_exclusiva_de_varias_fuentes_conserva_nombre_y_anio():
    assert elegir_fuentes("Usando únicamente observaciones.md y el estudio de 2025", DOCS,
                         ["observaciones.md", "estudio_2025.md"], exclusivo=True) == {"b", "c"}


def test_propuestas_desconocidas_no_se_usan_como_archivos():
    assert elegir_fuentes("Datos del estudio", DOCS, ["inventado.md", "estudio_2025.md"]) == {"a", "b", "c"}


def test_el_plan_no_puede_restringir_una_pregunta_abierta_a_una_fuente():
    assert elegir_fuentes("Compara los resultados medidos", DOCS,
                         ["estudio_2022.md"], exclusivo=True) == {"a", "b", "c"}


def test_busca_las_dos_partes_aunque_el_plan_omita_una_fuente(tmp_path):
    from servicio import rag
    vistos = []

    class Proveedor:
        modelo_embeddings = "prueba-seleccion-abierta"

        def vectores(self, textos, *, consulta=False):
            return [[1.0] + [0.0] * 767 for _ in textos]

        def preparar_busqueda(self, pregunta, **kwargs):
            return rag.PlanConsulta(accion="contenido", consultas=[pregunta],
                                    fuentes=["cadencia.txt"], exclusivo=True)

        def generar(self, pregunta, fragmentos):
            vistos.extend(fragmentos)
            return rag.SalidaModelo(respuesta="", evidencias=[])

    c = rag.Catalogo(tmp_path, "prueba", Proveedor())
    c.guardar("cadencia.txt", b"Las lecturas se realizan cada 7 segundos.")
    c.guardar("sensores.md", b"El sensor B4 tiene una cubierta verde.")
    c.consultar("Indica el intervalo de lecturas y la cubierta del sensor B4")
    assert {f["fuente"] for f in vistos} == {"cadencia.txt", "sensores.md"}


def unidad(id_, doc, texto, ordinal=0, tabla=False):
    return {"id": id_, "documento_id": doc, "fuente": doc + ".md", "texto": texto,
            "ordinal": ordinal, "tabla_completa": tabla}


def test_las_fuentes_de_una_comparacion_tienen_espacio_aunque_una_domine_el_ranking():
    opciones = [unidad(f"a:{i}", "a", f"metalicidad medida en la muestra {i}", i) for i in range(10)]
    opciones += [unidad("b:0", "b", "otra medida de metalicidad"), unidad("c:0", "c", "metalicidad en tabla")]
    resultado = combinar(opciones, [[u["id"] for u in opciones[:10]]], ["metalicidad"], limite_por_fuente=2)
    assert {u["documento_id"] for u in resultado[:3]} == {"a", "b", "c"}
    assert len([u for u in resultado if u["documento_id"] == "a"]) == 2


def test_una_tabla_completa_se_recupera_aunque_no_aparezca_en_los_vecinos_semanticos():
    opciones = [unidad("a:0", "a", "Resumen del estudio sobre los objetos.")]
    opciones += [unidad("a:1", "a", "Lista completa de objetos\n| Nombre |\n|---|\n| A |\n| B |", 1, True)]
    resultado = combinar(opciones, [["a:0"]], ["listame los objetos"], objetivo="lista", limite_por_fuente=1)
    assert resultado[0]["id"] == "a:1"


def test_la_lista_no_usa_otra_tabla_completa_de_un_universo_diferente():
    opciones = [unidad("a:0", "a", "Catálogo general de objetos", tabla=True),
                unidad("a:1", "a", "Muestra de objetos estudiados", 1, True),
                unidad("a:2", "a", "Descripción de la muestra", 2)]
    resultado = combinar(opciones, [["a:0", "a:1", "a:2"]], ["lista de objetos estudiados"],
                         objetivo="lista", tablas_preferidas={"a:1"})
    assert resultado[0]["id"] == "a:1"
    assert "a:0" not in {u["id"] for u in resultado}


def test_los_identificadores_con_espacios_y_guiones_bajos_coinciden_sin_confundir_otro_objeto():
    opciones = [unidad("a:0", "a", "| Ton_2 | FeH -0.73 |"), unidad("a:1", "a", "| Ter_2 | FeH -0.88 |", 1)]
    puntuaciones = puntuar_palabras(opciones, ["Metalicidad de Ton 2"])
    assert puntuaciones["a:0"] > puntuaciones["a:1"]


def test_una_tabla_tiene_una_sola_unidad_y_todas_sus_filas_apuntan_a_ella():
    trozos = dict(enumerate(fragmentar("| Nombre | Valor |\n|---|---|\n| A | 1 |\n| B | 2 |")))
    unidades, mapa = unidades_documento({"documento_id": "a", "fuente": "a.md", "titulo": "Estudio"}, trozos, reunir_tabla)
    assert len(unidades) == 1
    assert mapa[0] == mapa[1]
    assert "| A | 1 |" in unidades[0]["texto"] and "| B | 2 |" in unidades[0]["texto"]


def test_el_resumen_del_estudio_se_conserva_junto_a_los_pasajes_priorizados(tmp_path, monkeypatch):
    from servicio import rag
    vistos = []

    class Proveedor:
        modelo_embeddings = "prueba-resumen"

        def vectores(self, textos, *, consulta=False):
            return [[1.0] + [0.0] * 767 for _ in textos]

        def generar(self, pregunta, fragmentos):
            vistos.extend(fragmentos)
            return rag.SalidaModelo(respuesta="", evidencias=[])

    c = rag.Catalogo(tmp_path, "prueba", Proveedor())
    c.guardar("estudio.md", ("# Estudio\n## Abstract\nResultado propio: distancia 7.1 kpc.\n"
                            "## Introduction\n" + "Distancias anteriores de otros estudios. " * 100).encode())
    # Simula que los candidatos mejor puntuados son antecedentes, no el resumen.
    monkeypatch.setattr(rag, "combinar", lambda unidades, *a, **k: [u for u in unidades if u["ordinal"] > 0][:1])
    c.consultar("distancia del estudio")
    assert any("Resultado propio: distancia 7.1 kpc." in f["texto"] for f in vistos)
    assert any("Distancias anteriores" in f["texto"] for f in vistos)
