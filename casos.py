"""Los mismos casos para pytest y para el cliente HTTP real."""

from pathlib import Path


LARGA = "a" * 600

CASOS = [
    {"id": "V-01", "descripcion": "cargar una nota de práctica",
     "metodo": "POST", "ruta": "/documentos",
     "archivo": "docs/datos_prueba/ficha_nublado.txt",
     "estado": 201, "contiene": '"fuente":"ficha_nublado.txt"'},
    {"id": "V-02", "descripcion": "consulta con dato y fuente de la nota cargada",
     "metodo": "POST", "ruta": "/consultas",
     "preparar_archivo": "docs/datos_prueba/plan_transito.txt",
     "json": {"pregunta": "¿Cada cuánto se planifican las tomas?"},
     "estado": 200, "contiene": '"fuentes":["plan_transito.txt"]',
     "tambien_contiene": "cada 10 minutos"},
    {"id": "V-03", "descripcion": "consulta sin información suficiente",
     "metodo": "POST", "ruta": "/consultas",
     "json": {"pregunta": "¿Por qué brilla el Sol?"},
     "estado": 200, "contiene": '"fuentes":[]',
     "tambien_contiene": "No tengo información suficiente"},
    {"id": "V-04", "descripcion": "comprobación de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": '"estado":"ok"'},
    {"id": "V-05", "descripcion": "consultar un documento recién cargado",
     "metodo": "GET", "ruta": "/documentos/{documento_id}",
     "preparar_archivo": "docs/datos_prueba/registro_sesion.md",
     "estado": 200, "contiene": '"fuente":"registro_sesion.md"'},
    {"id": "I-01", "descripcion": "falta la pregunta",
     "metodo": "POST", "ruta": "/consultas", "json": {},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "CA-02: pregunta vacía",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": ""},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-03", "descripcion": "pregunta solo con espacios",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": "   "},
     "estado": 422, "contiene": "at least 3 characters"},
    {"id": "I-04", "descripcion": "CA-02: pregunta de 600 caracteres",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": LARGA},
     "estado": 422, "contiene": "at most 500 characters"},
    {"id": "I-05", "descripcion": "pregunta de tipo incorrecto",
     "metodo": "POST", "ruta": "/consultas", "json": {"pregunta": 123},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-06", "descripcion": "cuerpo que no es JSON válido",
     "metodo": "POST", "ruta": "/consultas", "contenido": '{"pregunta": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-07", "descripcion": "identificador de documento mal formado",
     "metodo": "GET", "ruta": "/documentos/ABC",
     "estado": 422, "contiene": "documento_id"},
    {"id": "I-08", "descripcion": "documento que no existe",
     "metodo": "GET", "ruta": "/documentos/DOC-000000000000",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-09", "descripcion": "método no permitido",
     "metodo": "GET", "ruta": "/consultas",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-10", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-11", "descripcion": "extensión de archivo no admitida",
     "metodo": "POST", "ruta": "/documentos",
     "archivo": "docs/datos_prueba/ficha_nublado.txt",
     "nombre_archivo": "ficha_nublado.pdf",
     "estado": 400, "contiene": "archivo_invalido"},
]


def _enviar_archivo(cliente, ruta, nombre=None):
    archivo_ruta = Path(__file__).resolve().parent / ruta
    with archivo_ruta.open("rb") as archivo:
        return cliente.request(
            "POST", "/documentos",
            files={"archivo": (nombre or archivo_ruta.name, archivo, "text/plain")},
        )


def ejecutar_caso(cliente, caso):
    """Envía un caso con TestClient o con un cliente HTTP real.

    Las consultas que necesitan un archivo lo cargan en el mismo caso. El GET
    usa el identificador que devuelve esa carga, que cambia en cada ejecución.
    """
    ruta = caso["ruta"]
    if "preparar_archivo" in caso:
        preparacion = _enviar_archivo(cliente, caso["preparar_archivo"])
        if preparacion.status_code != 201:
            return False, preparacion.status_code, preparacion.text
        if "{documento_id}" in ruta:
            documento_id = preparacion.json()["documento_id"]
            ruta = ruta.replace("{documento_id}", documento_id)

    if "archivo" in caso:
        respuesta = _enviar_archivo(cliente, caso["archivo"], caso.get("nombre_archivo"))
    elif "contenido" in caso:
        respuesta = cliente.request(
            caso["metodo"], ruta,
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        respuesta = cliente.request(
            caso["metodo"], ruta, json=caso.get("json")
        )
    ok = respuesta.status_code == caso["estado"] and caso["contiene"] in respuesta.text
    if "tambien_contiene" in caso:
        ok = ok and caso["tambien_contiene"] in respuesta.text
    return ok, respuesta.status_code, respuesta.text
