import pytest

from servicio import logica
from servicio.rag import Catalogo, SalidaModelo, Evidencia, fragmentar


class ProveedorFalso:
    modelo_embeddings = "falso-test"

    def __init__(self):
        self.llamadas = 0
        self.salida = SalidaModelo(respuesta="El dato es 42.", evidencias=[Evidencia(fragmento=1)])

    def vectores(self, textos, *, consulta=False):
        self.llamadas += 1
        return [[1.0] + [0.0] * 767 for _ in textos]

    def generar(self, pregunta, fragmentos):
        return self.salida


def test_reabrir_catalogo_conserva_el_documento(tmp_path):
    proveedor = ProveedorFalso()
    primero = Catalogo(tmp_path, "ensayo", proveedor)
    carga = primero.guardar("nota.md", b"El dato es 42.")
    segundo = Catalogo(tmp_path, "ensayo", proveedor)
    assert segundo.obtener(carga["documento_id"]) == carga
    assert segundo.responder("Cual es el dato?") == ("El dato es 42.", ["nota.md"])


def test_repetir_carga_no_duplica_ni_calcula_embeddings(tmp_path):
    proveedor = ProveedorFalso()
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    carga = indice.guardar("nota.md", b"42")
    llamadas = proveedor.llamadas
    assert indice.guardar("nota.md", b"42") == carga
    assert proveedor.llamadas == llamadas
    assert indice.indice.count() == 1


def test_reemplazar_archivo_no_deja_fragmentos_viejos(tmp_path):
    indice = Catalogo(tmp_path, "ensayo", ProveedorFalso())
    carga = indice.guardar("nota.md", b"42")
    indice.guardar("nota.md", b"43")
    assert indice.obtener(carga["documento_id"])["fragmentos_indexados"] == 1
    assert indice.indice.get(include=["documents"])["documents"] == ["43"]


def test_catalogos_no_se_mezclan(tmp_path):
    proveedor = ProveedorFalso()
    uno = Catalogo(tmp_path, "ensayo", proveedor)
    dos = Catalogo(tmp_path, "papers", proveedor)
    carga = uno.guardar("nota.md", b"42")
    assert dos.obtener(carga["documento_id"]) is None
    assert dos.responder("Dato?") == (logica.SIN_CONTEXTO, [])


def test_cambiar_embeddings_exige_otro_indice(tmp_path):
    Catalogo(tmp_path, "ensayo", ProveedorFalso())
    otro = ProveedorFalso()
    otro.modelo_embeddings = "otro"
    with pytest.raises(ValueError, match="otro modelo"):
        Catalogo(tmp_path, "ensayo", otro)


@pytest.mark.parametrize("fragmento", [99, 999])
def test_citas_invalidas_producen_abstencion(tmp_path, fragmento):
    proveedor = ProveedorFalso()
    proveedor.salida = SalidaModelo(respuesta="Inventado", evidencias=[Evidencia(fragmento=fragmento)])
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    indice.guardar("nota.md", b"42")
    assert indice.responder("Dato?") == (logica.SIN_CONTEXTO, [])


def test_cada_fila_conserva_los_encabezados_de_la_tabla():
    trozos = fragmentar("# Observaciones\n| Nombre | Valor |\n|---|---|\n| A | 42 |\n| B | 43 |")
    filas = [t for t in trozos if "| A |" in t or "| B |" in t]
    assert len(filas) == 2
    assert all("| Nombre | Valor |" in t and "# Observaciones" in t for t in filas)


def test_un_cumulo_reune_campos_de_varias_tablas_sin_perder_unidades():
    texto = (
        "## Química\n| Cluster Name | FeH [dex] |\n|---|---|\n| Ton_2 | -0.73 |\n\n"
        "## Distancias\n| Cluster Name | Rsun [kpc] |\n|---|---|\n| Ton_2 | 6.99 |"
    )
    filas = [t for t in fragmentar(texto) if "| Ton_2 |" in t]
    assert len(filas) == 1
    assert "FeH [dex]" in filas[0] and "Rsun [kpc]" in filas[0]
    assert "-0.73" in filas[0] and "6.99" in filas[0]


def test_api_real_carga_y_consulta_el_catalogo(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient
    from servicio import rag
    from servicio.main import app

    indice = Catalogo(tmp_path, "ensayo", ProveedorFalso())
    monkeypatch.setattr(rag, "catalogo", lambda: indice)
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("RAG_HABILITADO", "1")
    monkeypatch.setenv("API_KEY", "valor-falso-solo-test")
    with TestClient(app) as cliente:
        carga = cliente.post("/documentos", files={"archivo": ("nota.md", b"42")})
        assert carga.status_code == 201
        assert carga.json()["fragmentos_indexados"] > 0
        assert cliente.get("/documentos/" + carga.json()["documento_id"]).json() == carga.json()
        assert cliente.post("/consultas", json={"pregunta": "El dato?"}).json()["fuentes"] == ["nota.md"]


def test_otra_redaccion_se_compara_por_criterios_pero_cambiar_el_dato_falla():
    import ejecutar_escenarios as ee
    import httpx2

    esperado = {"estado": 200, "contiene": ["42"], "fuentes": ["nota.md"]}

    def medir(texto):
        respuesta = httpx2.Response(200, json={"respuesta": texto, "fuentes": ["nota.md"]})
        motivos, cuerpo = ee.evaluar(esperado, respuesta)
        return [{"id": "E-test", "estado": 200, "motivos": motivos, "cuerpo": cuerpo}]

    primera, segunda, error = medir("El dato es 42."), medir("Se informa un valor de 42."), medir("El dato es 43.")
    assert ee.firma_criterios(primera) == ee.firma_criterios(segunda)
    assert ee.firma_criterios(primera) != ee.firma_criterios(error)


def test_fallo_de_limpieza_no_mezcla_versiones_tras_reabrir(tmp_path, monkeypatch):
    proveedor = ProveedorFalso()
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    carga = indice.guardar("nota.md", b"42")

    def fallo(*args, **kwargs):
        raise OSError("Fallo de limpieza provocado")

    monkeypatch.setattr(type(indice.indice), "delete", fallo)
    indice.guardar("nota.md", b"43")
    proveedor.salida = SalidaModelo(respuesta="El dato es 43.", evidencias=[Evidencia(fragmento=1)])
    reabierto = Catalogo(tmp_path, "ensayo", proveedor)
    assert reabierto.indice.count() == 2
    assert reabierto.obtener(carga["documento_id"])["fragmentos_indexados"] == 1
    assert reabierto.responder("El dato?")[0] == "El dato es 43."


def test_fallo_al_publicar_conserva_version_anterior(tmp_path, monkeypatch):
    proveedor = ProveedorFalso()
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    indice.guardar("nota.md", b"42")

    def fallo(*args):
        raise OSError("Fallo de escritura provocado")

    monkeypatch.setattr(indice, "publicar", fallo)
    with pytest.raises(OSError):
        indice.guardar("nota.md", b"43")
    reabierto = Catalogo(tmp_path, "ensayo", proveedor)
    assert reabierto.responder("El dato?")[0] == "El dato es 42."


def test_otra_receta_reindexa_los_mismos_bytes(tmp_path, monkeypatch):
    from servicio import rag
    proveedor = ProveedorFalso()
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    indice.guardar("nota.md", b"42")
    llamadas = proveedor.llamadas
    monkeypatch.setattr(rag, "RECETA_FRAGMENTOS", "otra-receta-de-test")
    indice.guardar("nota.md", b"42")
    assert proveedor.llamadas > llamadas
    assert indice.indice.count() == 1


def test_primera_publicacion_fallida_permite_reintentar(tmp_path, monkeypatch):
    indice = Catalogo(tmp_path, "ensayo", ProveedorFalso())
    publicar = indice.publicar

    def fallo(*args):
        raise OSError("Primera publicación interrumpida")

    monkeypatch.setattr(indice, "publicar", fallo)
    with pytest.raises(OSError):
        indice.guardar("nota.md", b"42")
    monkeypatch.setattr(indice, "publicar", publicar)
    assert indice.guardar("nota.md", b"42")["fragmentos_indexados"] == 1


def test_otro_archivo_con_igual_contenido_no_reactiva_una_version_vieja(tmp_path, monkeypatch):
    proveedor = ProveedorFalso()
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    indice.guardar("primero.md", b"42")
    indice.guardar("segundo.md", b"42")

    def fallo(*args, **kwargs):
        raise OSError("Limpieza interrumpida")

    monkeypatch.setattr(type(indice.indice), "delete", fallo)
    indice.guardar("primero.md", b"43")
    vistos = []

    def generar(pregunta, fragmentos):
        vistos.extend(fragmentos)
        return SalidaModelo(respuesta="", evidencias=[])

    monkeypatch.setattr(proveedor, "generar", generar)
    indice.responder("Dato?")
    assert not any(f["fuente"] == "primero.md" and f["texto"] == "42" for f in vistos)
    assert any(f["fuente"] == "segundo.md" and f["texto"] == "42" for f in vistos)


def test_cita_con_escapes_distintos_conserva_valor_error_y_signo():
    from servicio.rag import normalizar_cita
    original = r"\[Fe/H\]$=-0.70\pm 0.05$"
    equivalente = r"[Fe/H]$=-0.70\\pm 0.05$"
    assert normalizar_cita(original) == normalizar_cita(equivalente)
    assert normalizar_cita(original) != normalizar_cita(equivalente.replace("-0.70", "-0.73"))
    assert normalizar_cita(original) != normalizar_cita(equivalente.replace("-0.70", "0.70"))


def test_varias_subconsultas_reunen_pasajes_sin_duplicarlos(tmp_path, monkeypatch):
    proveedor = ProveedorFalso()
    monkeypatch.setattr(proveedor, "preparar_busqueda", lambda pregunta, **kwargs: ["primero", "segundo"], raising=False)
    vistos = []

    def generar(pregunta, fragmentos):
        vistos.extend(fragmentos)
        assert pregunta == "Pregunta abierta sobre ambos documentos"
        return SalidaModelo(respuesta="", evidencias=[])

    monkeypatch.setattr(proveedor, "generar", generar)
    indice = Catalogo(tmp_path, "ensayo", proveedor)
    indice.guardar("primero.md", b"42")
    indice.guardar("segundo.md", b"43")
    indice.responder("Pregunta abierta sobre ambos documentos")
    assert len(vistos) == 2
    assert {f["fuente"] for f in vistos} == {"primero.md", "segundo.md"}


def test_las_citas_muestran_el_pasaje_original_sin_reescribirlo(tmp_path):
    indice = Catalogo(tmp_path, "ensayo", ProveedorFalso())
    original = "Dato con signos: 42 ± 0.03; unidad [km/s]."
    indice.guardar("nota.md", original.encode())
    salida = indice.consultar("Dato?")
    assert salida["evidencias"][0]["extracto"] == original
    assert salida["evidencias"][0]["fuente"] == "nota.md"
