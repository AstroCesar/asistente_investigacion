import json
from types import SimpleNamespace

from google.genai import types

from servicio.comparacion import _anclas, filtrar_propiedad, objetos_consulta
from servicio.rag import ProveedorGoogle
from servicio.recuperacion import terminos


CONSULTAS = ["AX-701 conductivity comparison differences", "AX-701 conductivity calibration"]


def pasaje(texto, titulo="Study of AX-701", seccion=""):
    return {"texto": texto, "titulo": titulo, "seccion_titulo": seccion}


def test_un_identificador_compuesto_no_es_la_propiedad_preguntada():
    assert objetos_consulta(CONSULTAS) == {"ax 701"}
    opciones = [pasaje("AX-701 has several measurements."), pasaje("Conductivity calibration is documented.")]
    assert _anclas(CONSULTAS, opciones, terminos) == {"conductivity"}


def test_la_propiedad_declarada_tiene_prioridad_sobre_la_rareza_del_nombre():
    assert _anclas(CONSULTAS, [pasaje("AX-701 temperature and conductivity.")], terminos,
                   tema="temperature") == {"temperature"}


def test_el_mismo_objeto_no_autoriza_usar_causas_de_otra_medicion():
    otro = pasaje("AX-701 pressure differences are due to the correction applied.", seccion="4.5 Pressure")
    propio = pasaje("Conductivity was measured using three different calibrations.", seccion="3 Conductivity")
    assert filtrar_propiedad([otro, propio], CONSULTAS) == [propio]


def test_un_metodo_hereda_el_objeto_del_titulo_del_trabajo():
    propio = pasaje("Conductivity calibration follows the reference scale.")
    ajeno = pasaje("Conductivity calibration follows another scale.", titulo="Study of BX-802")
    assert filtrar_propiedad([propio, ajeno], CONSULTAS, "conductivity") == [propio]


def test_un_apartado_de_la_propiedad_puede_aclarar_una_referencia_implicita():
    propio = pasaje("These differences depend on the selected calibration.", seccion="3 Conductivity")
    assert filtrar_propiedad([propio], CONSULTAS, "conductivity") == [propio]


def test_las_siglas_definidas_por_el_documento_no_se_pierden():
    u = pasaje("EC was measured using the reference scale.")
    u["siglas"] = {"ec": "electrical conductivity"}
    assert filtrar_propiedad([u], CONSULTAS, "conductivity") == [u]


def test_sin_identificador_no_se_restringe_a_un_objeto_inventado():
    opciones = [pasaje("Conductivity is measured by each study.", titulo="Laboratory results")]
    assert filtrar_propiedad(opciones, ["conductivity limitations", "conductivity methods"]) == opciones


def test_un_identificador_sin_guion_y_con_otra_caja_conserva_el_objeto():
    u = pasaje("Conductivity calibration uses reference standards.")
    assert filtrar_propiedad([u], ["ax701 conductivity", "ax701 calibration"], "conductivity") == [u]


def test_el_fragmento_final_puede_usar_su_ruta_de_apartados():
    u = pasaje("These differences depend on calibration.")
    u["secciones"] = [{"titulo": "3 Conductivity"}]
    assert filtrar_propiedad([u], CONSULTAS, "conductivity") == [u]


def test_el_planificador_conserva_el_tema_sin_otro_llamado():
    llamadas = []

    def responder(**kwargs):
        llamadas.append(kwargs)
        return SimpleNamespace(text=json.dumps({"accion": "contenido", "tema": "conductivity",
            "consultas": ["AX-701 conductivity"], "necesidades": ["conductivity calibration"],
            "objetivo": "comparacion"}))

    proveedor = ProveedorGoogle.__new__(ProveedorGoogle)
    proveedor.types, proveedor.modelo = types, "falso"
    proveedor.cliente = SimpleNamespace(models=SimpleNamespace(generate_content=responder))
    plan = proveedor.preparar_busqueda("Compara la conductividad de AX-701")
    assert plan.tema == "conductivity" and len(llamadas) == 1
    assert plan.consultas[-1] == "Compara la conductividad de AX-701"
