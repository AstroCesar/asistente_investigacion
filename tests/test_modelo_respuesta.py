import json
from types import SimpleNamespace

import pytest
from google.genai import types

from servicio import config, generacion, rag
from experimentos.generacion.comparar import comparar, entrada_traza, validar_salida


@pytest.mark.parametrize("valor", [None, "", "  "])
def test_sin_opcion_nueva_conserva_modelo_anterior(monkeypatch, valor):
    monkeypatch.delenv("MODEL_RESPUESTA", raising=False)
    if valor is not None:
        monkeypatch.setenv("MODEL_RESPUESTA", valor)
    assert config.modelo_respuesta("anterior") == "anterior"


def test_solo_la_generacion_usa_el_modelo_alternativo(monkeypatch):
    monkeypatch.setenv("MODEL_RESPUESTA", " alternativo ")
    llamadas = []

    def responder(**kwargs):
        llamadas.append(kwargs)
        datos = json.loads(kwargs["contents"])
        if "ambito_del_catalogo" in datos:
            return SimpleNamespace(text=json.dumps({"accion": "contenido", "consultas": []}))
        if "tablas" in datos:
            return SimpleNamespace(text='{"tablas": []}')
        return SimpleNamespace(text='{"respuesta":"17", "evidencias":[{"fragmento":1}]}')

    proveedor = rag.ProveedorGoogle.__new__(rag.ProveedorGoogle)
    proveedor.types = types
    proveedor.modelo = "anterior"
    proveedor.modelo_embeddings = "vectores-sin-cambios"
    proveedor.cliente = SimpleNamespace(models=SimpleNamespace(generate_content=responder))
    proveedor.preparar_busqueda("Dame la lectura del sensor")
    proveedor.seleccionar_tablas("Dame la lectura", [])
    fragmentos = [{"fuente": "sensor.md", "texto": "La lectura es 17.", "foco": "La lectura es 17."}]
    assert proveedor.generar("Dame la lectura", fragmentos).respuesta == "17"
    assert [l["model"] for l in llamadas] == ["anterior", "anterior", "alternativo"]
    assert json.loads(llamadas[-1]["contents"])["fragmentos"] == rag.fragmentos_para_modelo(fragmentos)
    assert proveedor.modelo_embeddings == "vectores-sin-cambios" and proveedor.modelo == "anterior"


def test_error_del_candidato_no_llama_otro_modelo_en_silencio():
    llamadas = []

    def fallar(**kwargs):
        llamadas.append(kwargs["model"])
        raise RuntimeError("fallo-de-prueba")

    cliente = SimpleNamespace(models=SimpleNamespace(generate_content=fallar))
    with pytest.raises(RuntimeError):
        generacion.generar(cliente, types, modelo="candidato", pregunta="p", fragmentos=[], instruccion="i")
    assert llamadas == ["candidato"]


def test_entrada_guardada_se_repite_sin_recomprimir_ni_cambiar_instrucciones(tmp_path):
    datos = {"pregunta": "Pregunta", "fragmentos": [{"texto": "Pasaje exacto.", "foco": "Pasaje"}],
             "instruccion": rag.INSTRUCCION}
    ruta = tmp_path / "traza.json"
    ruta.write_text(json.dumps({"id": "ensayo", "etapas": [{"etapa": "entrada_modelo", "datos": datos}]}))
    _, entrada = entrada_traza(ruta)
    assert entrada == datos and entrada["fragmentos"][0]["texto"] == "Pasaje exacto."
    datos["instruccion"] = "Otras instrucciones"
    ruta.write_text(json.dumps({"etapas": [{"etapa": "entrada_modelo", "datos": datos}]}))
    with pytest.raises(ValueError, match="instrucciones"):
        entrada_traza(ruta)


def test_no_se_acepta_una_cita_inexistente_ni_un_caso_sin_citas():
    with pytest.raises(ValueError, match="no recibió"):
        validar_salida('{"respuesta":"17", "evidencias":[{"fragmento":2}]}', [{"texto": "17"}])
    caso = {"caso": "Sensor", "observacion": "17", "alcance": "ensayo", "limites": "uno", "evidencias": []}
    with pytest.raises(ValueError, match="sin evidencia"):
        validar_salida(json.dumps({"respuesta": "17", "evidencias": [], "casos": [caso]}), [])


def test_comparacion_reutiliza_la_misma_entrada_y_conserva_los_errores(tmp_path):
    ruta = tmp_path / "traza.json"
    datos = {"pregunta": "Lectura?", "fragmentos": [{"fuente": "sensor.md", "texto": "Lectura 17."}],
             "instruccion": rag.INSTRUCCION}
    ruta.write_text(json.dumps({"id": "ensayo", "etapas": [{"etapa": "entrada_modelo", "datos": datos}]}))
    llamadas = []

    def responder(**kwargs):
        llamadas.append(kwargs)
        if kwargs["model"] == "candidato":
            raise RuntimeError("detalle-privado-no-guardar")
        return SimpleNamespace(text='{"respuesta":"17", "evidencias":[{"fragmento":1}]}')

    salida = tmp_path / "comparacion.json"
    informe = comparar(SimpleNamespace(models=SimpleNamespace(generate_content=responder)), types,
        [{"id": "ensayo", "traza": ruta}], ["actual", "candidato"], 1, salida)
    assert len(llamadas) == 2
    assert llamadas[0]["contents"] == llamadas[1]["contents"]
    assert llamadas[0]["config"] == llamadas[1]["config"]
    assert informe["resultados"][0]["entrada_sha256"] == informe["resultados"][1]["entrada_sha256"]
    assert [r["estado"] for r in informe["resultados"]] == ["estructura_valida", "error"]
    assert "detalle-privado-no-guardar" not in salida.read_text()


def test_la_traza_identifica_el_modelo_elegido_y_sus_parametros(tmp_path, monkeypatch):
    from servicio import trazas

    monkeypatch.setenv("TRAZAS_HABILITADAS", "1")
    monkeypatch.setenv("TRAZAS_DIRECTORIO", str(tmp_path))
    cliente = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **_: SimpleNamespace(text="{}")))
    with trazas.consulta("Lectura?"):
        generacion.generar(cliente, types, modelo="alternativo", pregunta="Lectura?",
                           fragmentos=[], instruccion="Solo con evidencia")
    traza = json.loads(next(tmp_path.glob("rag-traza-*.json")).read_text(encoding="utf-8"))
    entrada = traza["etapas"][0]["datos"]
    assert entrada["modelo"] == "alternativo"
    assert entrada["parametros"]["temperature"] == 0
    assert entrada["parametros"]["response_mime_type"] == "application/json"
