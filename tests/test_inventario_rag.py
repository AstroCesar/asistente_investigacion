from servicio.rag import Catalogo, Evidencia, PlanConsulta, SalidaModelo


class ProveedorInventario:
    modelo_embeddings = "inventario-test"

    def __init__(self):
        self.plan = PlanConsulta(accion="contar_documentos", tipo_documento="articulo")
        self.pregunta_generada = None

    def vectores(self, textos, *, consulta=False):
        assert not consulta, "El inventario no necesita búsqueda por embeddings"
        return [[1.0] + [0.0] * 767 for _ in textos]

    def preparar_busqueda(self, pregunta, **kwargs):
        return self.plan

    def generar(self, pregunta, fragmentos):
        self.pregunta_generada = pregunta
        return SalidaModelo(respuesta="El más antiguo es de 2022.", evidencias=[Evidencia(fragmento=1)])


def articulo(titulo="CAPOS: ensayo", doi="10.1234/uno", autores='["Ana Pérez", "Luis Soto"]'):
    return f'---\ntitle: "{titulo}"\nauthors: {autores}\nyear: 2022\ndoi: "{doi}"\n---\n\n# {titulo}\n'.encode() + b"Contenido. " * 200


def test_cuenta_articulos_completos_sin_contar_fragmentos_ni_tablas(tmp_path):
    proveedor = ProveedorInventario()
    catalogo = Catalogo(tmp_path, "prueba", proveedor)
    catalogo.guardar("paper.md", articulo())
    catalogo.guardar("tabla.md", b'---\ntitle: "Medidas"\ndata_rows: 2\n---\n# Medidas\nA: 42')
    assert catalogo.indice.count() > 2
    salida = catalogo.consultar("cuantos papers cargue?")
    assert "1 artículos" in salida["respuesta"]
    assert salida["fuentes"] == ["paper.md"]
    proveedor.plan = PlanConsulta(accion="contar_documentos")
    assert "2 documentos" in catalogo.consultar("y archivos?")["respuesta"]


def test_actualizacion_y_doi_repetido_no_inflan_articulos(tmp_path):
    catalogo = Catalogo(tmp_path, "prueba", ProveedorInventario())
    catalogo.guardar("paper.md", articulo())
    catalogo.guardar("copia.md", articulo(doi="https://doi.org/10.1234/uno"))
    catalogo.guardar("paper.md", articulo(titulo="CAPOS: versión corregida"))
    salida = catalogo.consultar("cuantos papers?")
    assert "1 artículos" in salida["respuesta"]
    assert len(salida["fuentes"]) == 1


def test_autores_y_tema_sin_tildes_no_necesitan_pregunta_literal(tmp_path):
    proveedor = ProveedorInventario()
    proveedor.plan = PlanConsulta(accion="contar_autores", tema="Ana Perez 2022", tipo_documento="articulo")
    catalogo = Catalogo(tmp_path, "prueba", proveedor)
    catalogo.guardar("paper.md", articulo())
    assert "2 autores" in catalogo.consultar("cauntos autores tiene el de ana?")["respuesta"]
    proveedor.plan.accion = "listar_autores"
    salida = catalogo.consultar("y quienes son?")
    assert "Ana Pérez; Luis Soto" in salida["respuesta"]


def test_lista_de_autores_ausente_no_se_presenta_como_cero(tmp_path):
    proveedor = ProveedorInventario()
    proveedor.plan = PlanConsulta(accion="contar_autores", tipo_documento="articulo")
    catalogo = Catalogo(tmp_path, "prueba", proveedor)
    catalogo.guardar("paper.md", articulo(autores='"No disponible"'))
    salida = catalogo.consultar("cuantos autores?")
    assert "no tiene una lista de autores completa" in salida["respuesta"]
    assert "0 autores" not in salida["respuesta"]


def test_consulta_general_de_metadatos_conserva_pregunta_original(tmp_path):
    proveedor = ProveedorInventario()
    proveedor.plan = PlanConsulta(accion="consultar_metadatos", tipo_documento="articulo")
    catalogo = Catalogo(tmp_path, "prueba", proveedor)
    catalogo.guardar("paper.md", articulo())
    pregunta = "cual es el mas antiguo que cargue?"
    salida = catalogo.consultar(pregunta)
    assert proveedor.pregunta_generada == pregunta
    assert salida["fuentes"] == ["paper.md"]
    assert '"anio": "2022"' in salida["evidencias"][0]["extracto"]
