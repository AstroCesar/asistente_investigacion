import json
from types import SimpleNamespace

from servicio.rag import ProveedorGoogle
from servicio.recuperacion import combinar, cubrir_necesidades, identificadores, ventana_evidencia


def pasaje(nombre, texto, ordinal, doc="a"):
    return {"id": nombre, "texto": texto, "ordinal": ordinal,
            "documento_id": doc, "fuente": doc + ".md", "titulo": "Ensayo",
            "seccion": nombre, "es_tabla": False}


def test_reserva_casos_y_limitaciones_aunque_el_ranking_general_repita_el_tema():
    generales = [pasaje(f"g{i}", "Sensor detections signal measurement results.", i * 3) for i in range(6)]
    caso = pasaje("excepcion", "Sensor B7 has no signal detections.", 30)
    limite = pasaje("limite", "Sensor B7 has only two measurements; the sample limits inference.", 40)
    comparacion = pasaje("comparacion", "Sensor C8 has no signal detections in the comparison sample.", 50)
    necesidades = ["sensor no signal detections", "measurements sample limits"]
    filas = generales + [caso, limite, comparacion]
    resultado = combinar(filas, [[u["id"] for u in generales]], ["sensor results"],
                         limite_por_fuente=6, necesidades=necesidades,
                         rankings_necesidades={necesidades[0]: [["excepcion", "comparacion"]],
                                               necesidades[1]: [["limite"]]})
    assert {"excepcion", "limite", "comparacion"} <= {u["id"] for u in resultado}
    assert len(resultado) <= 6


def test_completa_el_hallazgo_con_un_pasaje_del_mismo_identificador():
    caso = pasaje("caso", "Sensor B7 has no signal detections.", 0)
    otro = pasaje("otro", "Sensor C8 had two measurements with unreliable noise.", 5)
    detalle = pasaje("detalle", "Sensor B7 had two measurements with unreliable noise.", 10)
    resultado = cubrir_necesidades([caso, otro, detalle], ["no signal detections"], {}, 3)
    assert caso in resultado and detalle in resultado
    assert otro not in resultado


def test_identificadores_no_dependen_de_nombres_de_un_catalogo():
    ids = identificadores("Device Q4 and Module R12 are shown in Figure 3 and Table 8.")
    assert "device q 4" not in ids
    assert "q 4" in ids and "r 12" in ids
    assert "figure 3" not in ids and "table 8" not in ids


def test_no_amplia_hacia_una_fuente_que_no_es_candidata():
    opciones = [pasaje("a0", "Sensor B7 no detection.", 0),
                pasaje("a1", "Sensor B7 sample was limited.", 5)]
    resultado = combinar(opciones, [], ["sensor"], limite_por_fuente=3,
                         necesidades=["no detection", "sample limited"],
                         rankings_necesidades={"sample limited": [["fuente_excluida:0"]]})
    assert {u["documento_id"] for u in resultado} == {"a"}


def test_plan_conserva_pregunta_y_valida_necesidades_sin_otra_llamada():
    from google.genai import types
    llamadas = []

    def generar(**kwargs):
        llamadas.append(kwargs)
        return SimpleNamespace(text=json.dumps({"accion": "contenido", "consultas": ["sensor results"],
            "necesidades": ["sensor detection limits", "sensor 999 result"], "objetivo": "comparacion"}))

    proveedor = ProveedorGoogle.__new__(ProveedorGoogle)
    proveedor.types = types
    proveedor.modelo = "falso"
    proveedor.cliente = SimpleNamespace(models=SimpleNamespace(generate_content=generar))
    plan = proveedor.preparar_busqueda("Compara los resultados y sus limitaciones")
    assert len(llamadas) == 1
    assert plan.necesidades == ["sensor detection limits"]
    assert plan.consultas[-1] == "Compara los resultados y sus limitaciones"


def test_una_negacion_sobre_otro_fenomeno_no_basta_para_priorizar_un_pasaje():
    u = pasaje("mezclado", "No temperature change was measured. Dissolved oxygen was detected.", 0)
    assert ventana_evidencia(u, "absence of dissolved oxygen")[0] == 0


def test_una_pregunta_positiva_no_activa_la_preferencia_por_ausencias():
    u = pasaje("ausencia", "Sensor C8 has no signal detections.", 0)
    assert ventana_evidencia(u, "evidence of sensor signal")[0] == 0


def test_el_detalle_del_caso_prioriza_limites_sobre_una_descripcion_general():
    caso = pasaje("caso", "Sensor B7 has no signal detections.", 0)
    general = pasaje("general", "Sensor B7 is a few degrees outside the nominal direction. The project studies signal detection limits.", 5)
    detalle = pasaje("detalle", "Sensor B7 has only two valid measurements.", 10)
    resultado = cubrir_necesidades([caso, general, detalle], ["no signal detections"], {}, 3)
    assert caso in resultado and detalle in resultado
    assert general not in resultado


def test_las_rutas_de_los_enlaces_no_se_toman_como_objetos_del_estudio():
    assert identificadores("Device Q4: [manual](https://example.org/Table6/F9)") == ["q 4"]


def test_la_salida_conserva_cada_caso_y_sus_limitaciones_con_evidencia():
    from servicio.rag import CasoDocumentado, Evidencia, SalidaModelo, presentar_respuesta
    salida = SalidaModelo(respuesta="Resumen que omite un caso.", evidencias=[],
                         aclaracion="La no detección no demuestra inexistencia.", casos=[
        CasoDocumentado(caso="B7", observacion="Sin detección.", alcance="Muestra principal.",
                        limites="Solo dos medidas.", evidencias=[Evidencia(fragmento=1)]),
        CasoDocumentado(caso="C8", observacion="Sin detección reportada.", alcance="Comparación externa.",
                        limites="Causa no documentada.", evidencias=[Evidencia(fragmento=2)]),
    ])
    respuesta = presentar_respuesta(salida, [{"fuente": "a.md", "texto": "B7."}, {"fuente": "b.md", "texto": "C8."}])
    assert all(t in respuesta["respuesta"] for t in ["B7", "C8", "dos medidas", "Comparación externa"])
    assert respuesta["fuentes"] == ["a.md", "b.md"]
    assert "no demuestra inexistencia" in respuesta["respuesta"]


def test_un_caso_sin_referencia_valida_no_se_presenta_como_documentado():
    from servicio.rag import CasoDocumentado, Evidencia, SalidaModelo, presentar_respuesta
    from servicio.logica import SIN_CONTEXTO
    salida = SalidaModelo(respuesta="Afirmación sin respaldo.", evidencias=[], casos=[
        CasoDocumentado(caso="B7", observacion="Ausencia.", alcance="Estudio.", limites="Desconocidas.",
                        evidencias=[Evidencia(fragmento=99)])])
    respuesta = presentar_respuesta(salida, [{"fuente": "a.md", "texto": "Otra información."}])
    assert respuesta["respuesta"] == SIN_CONTEXTO and respuesta["evidencias"] == []


def test_el_foco_es_texto_del_pasaje_y_no_cambia_el_original_de_la_cita():
    from servicio.rag import fragmentos_para_modelo
    original = {"numero": 1, "fuente": "a.md", "texto": "Contexto. Sensor B7: solo dos medidas. Otro tema.",
                "foco": "Sensor B7: solo dos medidas."}
    entrada = fragmentos_para_modelo([original])
    assert entrada[0]["texto"] == "Sensor B7: solo dos medidas."
    assert original["texto"].startswith("Contexto.") and entrada[0]["numero"] == 1


def test_un_foco_que_no_pertenece_al_original_se_ignora():
    from servicio.rag import fragmentos_para_modelo
    original = {"texto": "La medida fue -0.73.", "foco": "La medida fue +0.73."}
    assert fragmentos_para_modelo([original])[0]["texto"] == original["texto"]
