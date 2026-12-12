from copy import deepcopy

from servicio.logica import SIN_CONTEXTO
from servicio.rag import CasoDocumentado, Evidencia, SalidaModelo, presentar_respuesta


FRAGMENTOS = [{"fuente": "sensor.md", "texto": "The reading is 12 ± 0.4 units. Its cause is not established."}]


def test_contrato_conserva_respuesta_aclaracion_y_citas_sin_mutar_el_modelo():
    salida = SalidaModelo(respuesta="Hay diferencias entre las medidas.",
                         aclaracion="La lectura es 12 ± 0.4 unidades; la causa no está establecida.",
                         evidencias=[Evidencia(fragmento=1)])
    anterior = deepcopy(salida)
    r = presentar_respuesta(salida, FRAGMENTOS)
    assert r["respuesta"] == salida.respuesta + "\n\n" + salida.aclaracion
    assert r["fuentes"] == ["sensor.md"] and r["evidencias"][0]["fragmento"] == 1
    assert salida == anterior


def test_sin_evidencia_no_promueve_una_aclaracion_como_respuesta():
    salida = SalidaModelo(respuesta="Una afirmación.", aclaracion="Un detalle sin fuente.", evidencias=[])
    assert presentar_respuesta(salida, FRAGMENTOS) == {"respuesta": SIN_CONTEXTO, "fuentes": [], "evidencias": []}


def test_una_cita_inexistente_tambien_invalida_la_aclaracion():
    salida = SalidaModelo(respuesta="Una afirmación.", aclaracion="Más detalles.", evidencias=[Evidencia(fragmento=8)])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == SIN_CONTEXTO


def test_respuesta_vacia_con_aclaracion_no_evade_la_abstencion():
    salida = SalidaModelo(respuesta=" ", aclaracion="Un detalle.", evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == SIN_CONTEXTO


def test_no_repite_una_aclaracion_que_ya_esta_en_la_respuesta():
    salida = SalidaModelo(respuesta="La lectura es 12. La causa no está establecida.",
                         aclaracion="La causa no está establecida.", evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == salida.respuesta


def test_sin_aclaracion_conserva_el_formato_anterior():
    salida = SalidaModelo(respuesta="La lectura es 12.", evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == salida.respuesta


def test_con_casos_no_duplica_la_aclaracion_que_ya_se_incluia():
    salida = SalidaModelo(respuesta="Resumen.", aclaracion="La no detección no prueba ausencia.", evidencias=[],
        casos=[CasoDocumentado(caso="A1", observacion="Sin detección.", alcance="Muestra pequeña.",
                               limites="Solo dos medidas.", evidencias=[Evidencia(fragmento=1)])])
    r = presentar_respuesta(salida, FRAGMENTOS)
    assert "A1" in r["respuesta"] and r["respuesta"].count(salida.aclaracion) == 1


def test_dato_ausente_no_admite_una_cita_sobre_otro_atributo():
    salida = SalidaModelo(respuesta="No figura el voltaje; la lectura disponible es 12.",
                         responde_pregunta=False, evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS) == {
        "respuesta": SIN_CONTEXTO, "fuentes": [], "evidencias": []}


def test_casos_o_aclaraciones_no_evaden_el_estado_sin_respuesta():
    salida = SalidaModelo(respuesta="Otro dato.", responde_pregunta=False,
        aclaracion="Más contexto.", evidencias=[Evidencia(fragmento=1)],
        casos=[CasoDocumentado(caso="Sensor", observacion="Lectura 12.", alcance="Otra propiedad.",
                              limites="No informa el voltaje.", evidencias=[Evidencia(fragmento=1)])])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == SIN_CONTEXTO


def test_una_no_deteccion_documentada_puede_ser_una_respuesta():
    salida = SalidaModelo(respuesta="La muestra no presentó señal detectable.",
                         responde_pregunta=True, evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS)["fuentes"] == ["sensor.md"]


# Las tres de abajo son del bloque 43. Comprueban que la comprobacion de
# fundamentacion esta CONECTADA aqui, no solo que sus reglas funcionan
# por separado. Sin ellas, la ruta real podia quedarse sin puerta y mi
# matriz de riesgos no se enteraba: verificar_riesgos.py seguia dando
# 6 de 6 con la puerta anulada.


def test_una_cifra_que_no_esta_en_los_fragmentos_no_llega_al_usuario():
    salida = SalidaModelo(respuesta="La lectura es 99 unidades.",
                         evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == SIN_CONTEXTO


def test_un_documento_que_no_se_recupero_no_llega_al_usuario():
    salida = SalidaModelo(respuesta="Segun otro_informe.pdf la lectura es 12 unidades.",
                         evidencias=[Evidencia(fragmento=1)])
    assert presentar_respuesta(salida, FRAGMENTOS)["respuesta"] == SIN_CONTEXTO


def test_una_respuesta_apoyada_en_el_fragmento_sigue_saliendo():
    salida = SalidaModelo(respuesta="La lectura es 12 unidades.",
                         evidencias=[Evidencia(fragmento=1)])
    r = presentar_respuesta(salida, FRAGMENTOS)
    assert r["respuesta"] == "La lectura es 12 unidades."
    assert r["fuentes"] == ["sensor.md"]


def test_la_etiqueta_de_un_caso_no_puede_colar_un_dato_inventado():
    """El modelo elige como se llama cada caso.

    Quito la etiqueta antes de buscar cifras para que el "1" de "A1" no
    cuente como un dato que hay que respaldar. Pero solo si tiene forma
    de etiqueta: si quitara cualquier cosa, el modelo tendria un campo
    libre para sacar un archivo o una cifra inventados sin pasar por la
    comprobacion.
    """
    def con_caso(caso):
        salida = SalidaModelo(
            respuesta="Resumen.", evidencias=[],
            casos=[CasoDocumentado(caso=caso, observacion="Lectura 12.",
                                   alcance="Muestra pequena.",
                                   limites="Dos medidas.",
                                   evidencias=[Evidencia(fragmento=1)])])
        return presentar_respuesta(salida, FRAGMENTOS)["respuesta"]

    assert "A1" in con_caso("A1")
    assert con_caso("capos_2024.pdf") == SIN_CONTEXTO
    assert con_caso("99") == SIN_CONTEXTO
    # Sin cifras en el nombre: asi lo unico que puede pararlo es la
    # regla de documentos. Con "capos_2024.pdf" se paraba por el "2024"
    # y la prueba quedaba verde aunque esa regla estuviera apagada.
    assert con_caso("informe.pdf") == SIN_CONTEXTO
    # Y una etiqueta con mas digitos de los que exime la forma: sus
    # cifras se comprueban como cualquier otra.
    assert con_caso("A123") == SIN_CONTEXTO
