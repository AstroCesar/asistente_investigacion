import pytest

from servicio.rag import Catalogo, Evidencia, PlanConsulta, SalidaModelo


class ProveedorFalso:
    modelo_embeddings = "falso-parrafos"

    def __init__(self):
        self.vectores_generados = 0
        self.generaciones = 0
        self.contexto = None

    def vectores(self, textos, *, consulta=False):
        self.vectores_generados += 1
        return [[1.0] + [0.0] * 767 for _ in textos]

    def preparar_busqueda(self, pregunta, *, ambito=None):
        return PlanConsulta(accion="contenido", consultas=[pregunta], tema="conductivity")

    def generar(self, pregunta, fragmentos):
        self.generaciones += 1
        self.contexto = fragmentos
        return SalidaModelo(respuesta="The conductivity is 42 units.", evidencias=[Evidencia(fragmento=1)])


@pytest.mark.parametrize("opcion", ["0", "1"])
def test_catalogo_integra_la_opcion_sin_reindexar_ni_agregar_generaciones(tmp_path, monkeypatch, opcion):
    monkeypatch.setenv("RAG_CONTEXTO_PARRAFOS", opcion)
    proveedor = ProveedorFalso()
    catalogo = Catalogo(tmp_path, "ensayo-parrafos", proveedor)
    parrafo = "The conductivity is 42 units. " + "Measurement details are available. " * 70 + "This is not a causal proof."
    catalogo.guardar("sensor.md", ("# Sensor\n\n## Results\n\n" + parrafo).encode())
    antes = catalogo.indice.get(include=["documents", "metadatas"])
    llamadas = proveedor.vectores_generados
    catalogo.consultar("What conductivity was measured?")
    assert catalogo.indice.get(include=["documents", "metadatas"]) == antes
    assert proveedor.vectores_generados == llamadas + 1 and proveedor.generaciones == 1
    padres = [f for f in proveedor.contexto if "contexto_parrafo" in f]
    assert bool(padres) == (opcion == "1")
    assert all(f["texto"] == parrafo for f in padres)
    assert all("semilla_parrafo" not in f for f in proveedor.contexto)
