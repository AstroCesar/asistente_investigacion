import json
from types import SimpleNamespace

import pytest
from google.genai import types
from pydantic import ValidationError

from servicio import rag, revision_evidencia as re, trazas
from servicio.logica import SIN_CONTEXTO


FRAGMENTOS = [{"fuente": "sensor.md", "texto": "El sensor S9 registra 12 grados. No detectó señal durante la prueba."},
              {"fuente": "equipo.md", "texto": "El equipo pertenece al laboratorio."}]


def parte(pregunta, estado="respaldada", fragmentos=None):
    return {"parte_pregunta": pregunta, "estado": estado,
            "fragmentos": ([1] if estado == "respaldada" else []) if fragmentos is None else fragmentos,
            "motivo": "Dato explícito en el pasaje." if estado == "respaldada" else "Ese atributo no se informa."}


def proveedor(monkeypatch, revision, respuesta=None):
    monkeypatch.setenv("RAG_VERIFICAR_EVIDENCIA", "1")
    monkeypatch.setenv("MODEL_RESPUESTA", "redactor-prueba")
    llamadas = []
    def llamar(**kwargs):
        llamadas.append(kwargs)
        datos = json.loads(kwargs["contents"])
        if "revision_evidencia" not in datos:
            if isinstance(revision, Exception):
                raise revision
            return SimpleNamespace(text=json.dumps({"partes": revision}))
        return SimpleNamespace(text=json.dumps(respuesta or {
            "respuesta": "El sensor registra 12 grados.", "evidencias": [{"fragmento": 1}]}))
    p = rag.ProveedorGoogle.__new__(rag.ProveedorGoogle)
    p.modelo, p.types = "revisor-prueba", types
    p.cliente = SimpleNamespace(models=SimpleNamespace(generate_content=llamar))
    return p, llamadas


def test_contrato_calcula_respaldo_parcial_y_conserva_la_pregunta():
    pregunta = "Dame la temperatura y el voltaje del sensor S9"
    d = re.RevisionEvidencia(partes=[parte("temperatura"), parte("voltaje", "sin_respaldo")])
    assert d.comprobar(pregunta, FRAGMENTOS) is d
    assert d.estado == "parcial" and d.permitidos == [1]
    assert [p["estado"] for p in d.para_generacion()["partes"]] == ["respaldada", "sin_respaldo"]


def test_dato_ausente_detiene_la_redaccion_aunque_haya_otro_atributo(monkeypatch):
    pregunta = "Cuál es el voltaje del sensor S9?"
    p, llamadas = proveedor(monkeypatch, [parte(pregunta, "sin_respaldo")])
    salida = p.generar(pregunta, FRAGMENTOS)
    assert len(llamadas) == 1 and llamadas[0]["model"] == "revisor-prueba"
    assert rag.presentar_respuesta(salida, FRAGMENTOS) == {
        "respuesta": SIN_CONTEXTO, "fuentes": [], "evidencias": []}


def test_dato_presente_solo_envia_contexto_aprobado_y_mantiene_el_modelo(monkeypatch):
    pregunta = "Dame la temperatura del sensor S9"
    p, llamadas = proveedor(monkeypatch, [parte(pregunta)])
    salida = p.generar(pregunta, FRAGMENTOS)
    assert salida.respuesta == "El sensor registra 12 grados."
    assert [c["model"] for c in llamadas] == ["revisor-prueba", "redactor-prueba"]
    entrada = json.loads(llamadas[1]["contents"])
    assert len(entrada["fragmentos"]) == 1
    assert entrada["fragmentos"][0]["texto"] == FRAGMENTOS[0]["texto"]
    assert entrada["revision_evidencia"]["estado"] == "suficiente"
    assert entrada["pregunta"] == pregunta


def test_pregunta_compuesta_conserva_el_dato_y_declara_la_parte_ausente(monkeypatch):
    pregunta = "Dame la temperatura y el voltaje del sensor S9"
    p, llamadas = proveedor(monkeypatch, [parte("temperatura"), parte("voltaje", "sin_respaldo")],
        {"respuesta": "La temperatura es 12 grados; el voltaje no se informa.",
         "evidencias": [{"fragmento": 1}]})
    salida = rag.presentar_respuesta(p.generar(pregunta, FRAGMENTOS), FRAGMENTOS)
    assert "12 grados" in salida["respuesta"] and "no se informa" in salida["respuesta"]
    assert salida["fuentes"] == ["sensor.md"]
    assert json.loads(llamadas[1]["contents"])["revision_evidencia"]["estado"] == "parcial"


def test_negativa_documentada_puede_tener_respaldo(monkeypatch):
    pregunta = "El sensor detectó señal?"
    p, llamadas = proveedor(monkeypatch, [parte(pregunta)],
        {"respuesta": "No detectó señal durante la prueba.", "evidencias": [{"fragmento": 1}]})
    assert rag.presentar_respuesta(p.generar(pregunta, FRAGMENTOS), FRAGMENTOS)["fuentes"] == ["sensor.md"]
    assert len(llamadas) == 2


def test_identificadores_no_consecutivos_se_conservan(monkeypatch):
    pregunta = "A qué laboratorio pertenece el equipo?"
    p, llamadas = proveedor(monkeypatch, [parte(pregunta, fragmentos=[2])],
        {"respuesta": "Pertenece al laboratorio.", "evidencias": [{"fragmento": 2}]})
    salida = rag.presentar_respuesta(p.generar(pregunta, FRAGMENTOS), FRAGMENTOS)
    assert salida["fuentes"] == ["equipo.md"]
    assert json.loads(llamadas[1]["contents"])["fragmentos"][0]["numero"] == 2


def test_cita_fuera_del_contexto_aprobado_es_error_y_no_falta_de_datos(monkeypatch):
    pregunta = "Dame la temperatura del sensor S9"
    p, llamadas = proveedor(monkeypatch, [parte(pregunta)],
        {"respuesta": "Otra afirmación.", "evidencias": [{"fragmento": 2}]})
    with pytest.raises(re.ContratoEvidenciaInvalido):
        p.generar(pregunta, FRAGMENTOS)
    assert len(llamadas) == 2


def test_referencia_inexistente_rechazada_antes_de_redactar(monkeypatch):
    pregunta = "Dame la temperatura del sensor S9"
    p, llamadas = proveedor(monkeypatch, [parte(pregunta, fragmentos=[9])])
    with pytest.raises(re.ContratoEvidenciaInvalido):
        p.generar(pregunta, FRAGMENTOS)
    assert len(llamadas) == 1


def test_revisor_no_puede_cambiar_el_atributo_de_la_pregunta():
    d = re.RevisionEvidencia(partes=[parte("temperatura")])
    with pytest.raises(re.ContratoEvidenciaInvalido):
        d.comprobar("Dame el voltaje del sensor S9", FRAGMENTOS)


@pytest.mark.parametrize("valor", [True, "1", 0, -1])
def test_referencias_tienen_que_ser_enteros_positivos(valor):
    with pytest.raises(ValidationError):
        re.RevisionEvidencia(partes=[parte("temperatura", fragmentos=[valor])])


@pytest.mark.parametrize("partes", [[], [parte("x", fragmentos=[])],
    [parte("x", "sin_respaldo", [1])], [parte(" ")]])
def test_revision_vacia_o_contradictoria_no_se_presenta_como_abstencion(partes):
    with pytest.raises(ValidationError):
        re.RevisionEvidencia(partes=partes)


def test_error_del_proveedor_no_redacta_ni_cambia_de_modelo(monkeypatch):
    p, llamadas = proveedor(monkeypatch, RuntimeError("fallo simulado"))
    with pytest.raises(RuntimeError):
        p.generar("Dame la temperatura del sensor S9", FRAGMENTOS)
    assert len(llamadas) == 1


def test_opcion_desactivada_conserva_una_sola_generacion(monkeypatch):
    monkeypatch.setenv("RAG_VERIFICAR_EVIDENCIA", "0")
    monkeypatch.setenv("MODEL_RESPUESTA", "redactor-prueba")
    llamadas = []
    def llamar(**kwargs):
        llamadas.append(kwargs)
        return SimpleNamespace(text='{"respuesta":"12 grados", "evidencias":[{"fragmento":1}]}')
    p = rag.ProveedorGoogle.__new__(rag.ProveedorGoogle)
    p.modelo, p.types = "revisor-prueba", types
    p.cliente = SimpleNamespace(models=SimpleNamespace(generate_content=llamar))
    assert p.generar("Temperatura?", FRAGMENTOS).respuesta == "12 grados"
    assert len(llamadas) == 1 and "revision_evidencia" not in json.loads(llamadas[0]["contents"])


def test_traza_identifica_revision_y_redaccion_por_separado(tmp_path, monkeypatch):
    monkeypatch.setenv("TRAZAS_HABILITADAS", "1")
    monkeypatch.setenv("TRAZAS_DIRECTORIO", str(tmp_path))
    pregunta = "Dame la temperatura del sensor S9"
    p, _ = proveedor(monkeypatch, [parte(pregunta)])
    with trazas.consulta(pregunta):
        p.generar(pregunta, FRAGMENTOS)
    traza = json.loads(next(tmp_path.glob('rag-traza-*.json')).read_text(encoding='utf-8'))
    etapas = {e['etapa']: e['datos'] for e in traza['etapas']}
    assert etapas['revision_evidencia']['estado'] == 'suficiente'
    assert etapas['entrada_revision_evidencia']['modelo'] == 'revisor-prueba'
    assert etapas['entrada_modelo']['modelo'] == 'redactor-prueba'
