import json
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from servicio import rag, trazas
from servicio.main import app


@pytest.fixture
def entorno(tmp_path, monkeypatch):
    carpeta = tmp_path / "trazas"
    monkeypatch.setenv("TRAZAS_HABILITADAS", "1")
    monkeypatch.setenv("TRAZAS_DIRECTORIO", str(carpeta))
    monkeypatch.setenv("RAG_CATALOGO", "ensayo")
    return carpeta


class ProveedorFalso(rag.ProveedorGoogle):
    modelo_embeddings = "prueba-traza"

    def __init__(self):
        from google.genai import types
        self.types = types
        self.modelo = "modelo-falso"
        self.entrada = None
        self.fallar = False
        self.plan = rag.PlanConsulta(accion="contenido", consultas=["sensor reading"])
        self.cliente = SimpleNamespace(models=SimpleNamespace(generate_content=self.crear_respuesta))

    def crear_respuesta(self, **kwargs):
        self.entrada = json.loads(kwargs["contents"])
        if self.fallar:
            raise RuntimeError("detalle-reservado-del-proveedor")
        return SimpleNamespace(text=json.dumps({"respuesta": "La lectura es 17.", "evidencias": [{"fragmento": 1}]}))

    def vectores(self, textos, *, consulta=False):
        return [[1.] + [0.] * 767 for _ in textos]

    def preparar_busqueda(self, *args, **kwargs):
        return self.plan


def preparar_api(tmp_path, monkeypatch):
    proveedor = ProveedorFalso()
    catalogo = rag.Catalogo(tmp_path / "indice", "ensayo", proveedor)
    catalogo.guardar("sensor.md", b"# Sensor\nLa lectura del sensor Q4 es 17.")
    monkeypatch.setattr(rag, "catalogo", lambda: catalogo)
    monkeypatch.setenv("API_KEY", "valor-privado-del-entorno")
    monkeypatch.setenv("MODELO", "real")
    monkeypatch.setenv("RAG_HABILITADO", "1")
    return proveedor


def leer_unica(carpeta):
    archivos = list(carpeta.glob("rag-traza-*.json"))
    assert len(archivos) == 1
    return json.loads(archivos[0].read_text(encoding="utf-8"))


def test_consulta_http_conserva_plan_candidatos_contexto_exacto_y_respuesta(entorno, tmp_path, monkeypatch):
    proveedor = preparar_api(tmp_path, monkeypatch)
    with TestClient(app) as cliente:
        respuesta = cliente.post("/consultas", json={"pregunta": "Dame la lectura del sensor Q4"})
    assert respuesta.status_code == 200
    traza = leer_unica(entorno)
    etapas = {e["etapa"]: e["datos"] for e in traza["etapas"]}
    assert traza["estado"] == "completada" and not traza["captura_incompleta"]
    assert etapas["plan"]["accion"] == "contenido"
    assert etapas["recuperacion"]["candidatos"] and etapas["seleccion"]
    assert etapas["entrada_modelo"]["fragmentos"] == proveedor.entrada["fragmentos"]
    assert etapas["entrada_modelo"]["pregunta"] == proveedor.entrada["pregunta"]
    assert etapas["respuesta_api"] == respuesta.json()
    assert "valor-privado-del-entorno" not in json.dumps(traza)
    assert traza["codigo_sha256"]["rag.py"]


def test_el_error_se_registra_sin_copiar_el_mensaje_del_sdk(entorno, tmp_path, monkeypatch):
    proveedor = preparar_api(tmp_path, monkeypatch)
    proveedor.fallar = True
    with TestClient(app) as cliente:
        respuesta = cliente.post("/consultas", json={"pregunta": "Dame la lectura del sensor Q4"})
    assert respuesta.status_code == 503
    traza = leer_unica(entorno)
    assert traza["estado"] == "error" and traza["error"]["causa"] == "RuntimeError"
    assert "detalle-reservado-del-proveedor" not in json.dumps(traza)


def test_la_consulta_local_no_se_presenta_como_una_respuesta_del_modelo(entorno, tmp_path, monkeypatch):
    proveedor = preparar_api(tmp_path, monkeypatch)
    proveedor.plan = rag.PlanConsulta(accion="contar_documentos")
    with TestClient(app) as cliente:
        assert cliente.post("/consultas", json={"pregunta": "Cuantos archivos hay?"}).status_code == 200
    traza = leer_unica(entorno)
    etapas = {e["etapa"]: e["datos"] for e in traza["etapas"]}
    assert etapas["ruta"] == "inventario" and "entrada_modelo" not in etapas
    assert proveedor.entrada is None


def test_consultas_simultaneas_no_mezclan_sus_etapas(entorno):
    barrera = Barrier(2)

    def consultar(nombre):
        with trazas.consulta(nombre):
            barrera.wait(timeout=5)
            trazas.anotar("dato", {"nombre": nombre})

    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        list(ejecutor.map(consultar, ["uno", "dos"]))
    registros = [json.loads(p.read_text(encoding="utf-8")) for p in entorno.glob("*.json")]
    assert len(registros) == 2 and len({r["id"] for r in registros}) == 2
    # La traza ya no guarda el texto de la pregunta, solo su longitud,
    # asi que compruebo lo mismo sin el: cada traza conserva sus propios
    # datos y ninguna se mezclo con la otra.
    assert {r["etapas"][0]["datos"]["nombre"] for r in registros} == {"uno", "dos"}
    assert all(r["pregunta_longitud"] == 3 for r in registros)


def test_una_falla_de_escritura_no_reemplaza_la_respuesta_de_la_app(entorno, monkeypatch, caplog):
    def fallar(_):
        raise OSError("ruta-reservada")

    monkeypatch.setattr(trazas, "_guardar", fallar)
    with trazas.consulta("ensayo"):
        resultado = 17
    assert resultado == 17 and trazas._actual.get() is None
    assert "No se pudo guardar" in caplog.text and "ruta-reservada" not in caplog.text


def test_cada_etapa_conserva_su_estado_antes_de_modificar_los_candidatos(entorno):
    datos = {"candidatos": [{"texto": "Original"}], "fuentes": {"a", "b"}}
    with trazas.consulta("ensayo"):
        trazas.anotar("antes", datos)
        datos["candidatos"][0]["texto"] = "Modificado"
    assert leer_unica(entorno)["etapas"][0]["datos"]["candidatos"][0]["texto"] == "Original"


def test_se_puede_desactivar_y_leer_el_ultimo_registro_sin_proveedor(entorno, monkeypatch, capsys):
    with trazas.consulta("primera"):
        trazas.anotar("plan", {"accion": "contenido"})
    monkeypatch.setenv("TRAZAS_HABILITADAS", "0")
    with trazas.consulta("segunda"):
        trazas.anotar("dato", "no guardar")
    assert len(list(entorno.glob("*.json"))) == 1
    assert trazas.main([]) == 0
    guardado = json.loads(capsys.readouterr().out)
    assert guardado["pregunta_longitud"] == len("primera")
    assert guardado["etapas"] == ["plan"]
