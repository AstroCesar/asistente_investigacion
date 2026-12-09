"""Comprueba los endpoints publicados y sus errores con TestClient.

Uso: python verificar_servicio.py
La API es la del repositorio; las respuestas se prueban en modo simulado.
No necesita clave ni Docker y no comprueba Gemini ni la persistencia en Chroma.
"""

import io
import logging
import os
import re
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from servicio import logica
from servicio.main import app


cliente: TestClient
DATOS = Path(__file__).resolve().parent / "docs" / "datos_prueba"
PREGUNTA = "¿Cada cuánto se planifican las tomas?"


def salud_01():
    respuesta = cliente.get("/salud")
    datos = respuesta.json()
    ok = respuesta.status_code == 200 and datos == {
        "estado": "ok", "modelo_activo": "simulado",
        "entorno": "prueba_servicio", "modelo": "sin clave",
    }
    return ok, f"estado: {respuesta.status_code}; modo: {datos.get('modelo_activo')}"


def doc_01():
    respuesta = cliente.get("/docs")
    esquema = cliente.get("/openapi.json").json()
    rutas = set(esquema["paths"])
    esperadas = {"/salud", "/documentos", "/documentos/{documento_id}", "/consultas"}
    esperados = {
        ("/salud", "get"): (["sistema"], "Comprobar el servicio"),
        ("/documentos", "post"): (["documentos"], "Cargar un documento de texto"),
        ("/documentos/{documento_id}", "get"): (["documentos"], "Ver un documento cargado"),
        ("/consultas", "post"): (["consultas"], "Consultar los archivos cargados"),
    }
    grupos = {
        ruta: esquema["paths"][ruta][metodo].get("tags")
        for ruta, metodo in esperados
    }
    error_carga_documentado = "400" in esquema["paths"]["/documentos"]["post"]["responses"]
    ok = (
        respuesta.status_code == 200
        and esperadas <= rutas
        and error_carga_documentado
        and all(
            esquema["paths"][ruta][metodo].get("tags") == grupo
            and esquema["paths"][ruta][metodo].get("summary") == resumen
            for (ruta, metodo), (grupo, resumen) in esperados.items()
        )
    )
    return ok, f"/docs: {respuesta.status_code}; rutas: {sorted(rutas)}; grupos: {grupos}"


def doc_02():
    esquema = cliente.get("/openapi.json").json()
    modelos = esquema["components"]["schemas"]
    propios = (
        "Consulta", "Respuesta", "DocumentoCargado", "Salud", "CampoInvalido", "ErrorRespuesta"
    )
    sin_descripcion = [
        f"{nombre}.{campo}"
        for nombre in propios
        for campo, datos in modelos[nombre]["properties"].items()
        if not datos.get("description")
    ]
    ejemplo = modelos["Consulta"]["properties"]["pregunta"].get("examples", [])
    ok = not sin_descripcion and PREGUNTA in ejemplo
    return ok, f"campos sin descripción: {sin_descripcion}; ejemplo: {ejemplo}"


def ca_01():
    vacio = logica.total_documentos() == 0
    respuesta = cliente.post("/consultas", json={"pregunta": PREGUNTA})
    datos = respuesta.json()
    ok = vacio and respuesta.status_code == 200 and datos == {
        "respuesta": "No tengo información suficiente y verificada para responder esto.",
        "fuentes": [],
    }
    return ok, f"memoria vacía: {vacio}; estado: {respuesta.status_code}; respuesta: {datos}"


def ca_02():
    vacia = cliente.post("/consultas", json={"pregunta": ""})
    larga = cliente.post("/consultas", json={"pregunta": "x" * 600})
    ok = all(
        respuesta.status_code == 422
        and respuesta.json().get("codigo") == "entrada_invalida"
        and any(campo["campo"] == "pregunta" for campo in respuesta.json()["campos"])
        for respuesta in (vacia, larga)
    ) and "x" * 600 not in larga.text and any(
        "at most 500 characters" in campo["problema"]
        for campo in larga.json()["campos"]
    )
    return ok, f"pregunta vacía: {vacia.status_code}; 600 caracteres: {larga.status_code}"


def demo_carga_y_cita():
    nota = (DATOS / "plan_transito.txt").read_bytes()
    carga = cliente.post(
        "/documentos", files={"archivo": ("plan_transito.txt", nota, "text/plain")}
    )
    consulta = cliente.post("/consultas", json={"pregunta": PREGUNTA})
    datos = consulta.json()
    ok = (
        carga.status_code == 201
        and re.fullmatch(r"DOC-[0-9a-f]{12}", carga.json().get("documento_id", "")) is not None
        and carga.json()["fuente"] == "plan_transito.txt"
        and carga.json()["estado"] == "en_memoria"
        and carga.json()["fragmentos_indexados"] == 0
        and consulta.status_code == 200
        and "cada 10 minutos" in datos["respuesta"]
        and datos["fuentes"] == ["plan_transito.txt"]
        and b"cada 10 minutos" in nota
    )
    return ok, f"carga: {carga.status_code}; fuente citada: {datos['fuentes']}"


def demo_negacion_no_citada():
    nota = b"No se planifican tomas cada 10 minutos."
    carga = cliente.post(
        "/documentos", files={"archivo": ("contraejemplo.txt", nota, "text/plain")}
    )
    consulta = cliente.post("/consultas", json={"pregunta": PREGUNTA})
    datos = consulta.json()
    ok = (
        carga.status_code == 201
        and consulta.status_code == 200
        and datos["fuentes"] == []
        and datos["respuesta"] == logica.SIN_CONTEXTO
    )
    return ok, f"respuesta: {datos['respuesta']}; fuentes: {datos['fuentes']}"


def demo_tabla_sin_encabezado():
    nota = b"| Toma | Temperatura | Nota |\n| A2 | rojo | Dato de prueba |"
    carga = cliente.post(
        "/documentos", files={"archivo": ("otra_tabla.md", nota, "text/markdown")}
    )
    consulta = cliente.post("/consultas", json={"pregunta": "¿Qué filtro figura en la toma A2?"})
    datos = consulta.json()
    ok = (
        carga.status_code == 201
        and consulta.status_code == 200
        and datos["fuentes"] == []
        and datos["respuesta"] == logica.SIN_CONTEXTO
    )
    return ok, f"respuesta: {datos['respuesta']}; fuentes: {datos['fuentes']}"


def demo_tablas_mezcladas():
    nota = (
        b"| Toma | Filtro | Nota |\n| --- | --- | --- |\n| B3 | azul | prueba |\n\n"
        b"| Toma | Temperatura | Nota |\n| --- | --- | --- |\n| A2 | 90 grados | prueba |"
    )
    carga = cliente.post(
        "/documentos", files={"archivo": ("tablas_mezcladas.md", nota, "text/markdown")}
    )
    consulta = cliente.post("/consultas", json={"pregunta": "¿Qué filtro figura en la toma A2?"})
    datos = consulta.json()
    ok = (
        carga.status_code == 201
        and consulta.status_code == 200
        and datos["respuesta"] == logica.SIN_CONTEXTO
        and datos["fuentes"] == []
    )
    return ok, f"respuesta: {datos['respuesta']}; fuentes: {datos['fuentes']}"


def demo_filtro_vacio():
    nota = b"| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A2 |   | sin dato |"
    carga = cliente.post(
        "/documentos", files={"archivo": ("filtro_vacio.md", nota, "text/markdown")}
    )
    consulta = cliente.post("/consultas", json={"pregunta": "¿Qué filtro figura en la toma A2?"})
    datos = consulta.json()
    ok = (
        carga.status_code == 201
        and consulta.status_code == 200
        and datos["respuesta"] == logica.SIN_CONTEXTO
        and datos["fuentes"] == []
    )
    return ok, f"respuesta: {datos['respuesta']}; fuentes: {datos['fuentes']}"


def demo_sin_respuesta():
    respuesta = cliente.post("/consultas", json={"pregunta": "¿Cuál es la masa de Júpiter?"})
    datos = respuesta.json()
    ok = respuesta.status_code == 200 and datos["fuentes"] == [] and "No tengo" in datos["respuesta"]
    return ok, f"estado: {respuesta.status_code}; fuentes: {datos['fuentes']}"


def demo_archivo_vacio():
    respuesta = cliente.post(
        "/documentos", files={"archivo": ("vacio.txt", b"", "text/plain")}
    )
    ok = respuesta.status_code == 400 and respuesta.json().get("codigo") == "archivo_invalido"
    return ok, f"estado: {respuesta.status_code}; código: {respuesta.json().get('codigo')}"


def demo_markdown():
    nota = (DATOS / "registro_sesion.md").read_bytes()
    carga = cliente.post(
        "/documentos", files={"archivo": ("registro_sesion.md", nota, "text/markdown")}
    )
    consulta = cliente.post("/consultas", json={"pregunta": "¿Qué filtro figura en la toma A2?"})
    datos = consulta.json()
    ok = (
        carga.status_code == 201
        and consulta.status_code == 200
        and "rojo" in datos["respuesta"]
        and datos["fuentes"] == ["registro_sesion.md"]
        and b"| A2 | rojo |" in nota
    )
    return ok, f"carga: {carga.status_code}; fuente citada: {datos['fuentes']}"


def demo_pregunta_distinta():
    consulta = cliente.post("/consultas", json={"pregunta": "¿Cuánto cuesta el filtro de A2?"})
    datos = consulta.json()
    ok = (
        consulta.status_code == 200
        and datos["respuesta"] == logica.SIN_CONTEXTO
        and datos["fuentes"] == []
    )
    return ok, f"respuesta: {datos['respuesta']}; fuentes: {datos['fuentes']}"


def v36_entradas_invalidas():
    casos = [
        ("espacios", cliente.post("/consultas", json={"pregunta": "   "}), "pregunta"),
        ("tipo", cliente.post("/consultas", json={"pregunta": 123}), "pregunta"),
        ("ausente", cliente.post("/consultas", json={}), "pregunta"),
        (
            "json roto",
            cliente.post(
                "/consultas", content=b'{"pregunta": ',
                headers={"Content-Type": "application/json"},
            ),
            "cuerpo",
        ),
        ("archivo ausente", cliente.post("/documentos", files={}), "archivo"),
    ]
    ok = all(
        respuesta.status_code == 422
        and respuesta.json().get("codigo") == "entrada_invalida"
        and set(respuesta.json()) == {"codigo", "mensaje", "campos"}
        and any(campo["campo"] == esperado for campo in respuesta.json()["campos"])
        and "input" not in respuesta.text
        for _, respuesta, esperado in casos
    ) and any(
        campo["campo"] == "cuerpo" and campo["problema"] == "JSON decode error"
        for campo in casos[3][1].json()["campos"]
    )
    return ok, f"estados: {[(nombre, respuesta.status_code) for nombre, respuesta, _ in casos]}"


def v36_recurso_ausente():
    invalido = cliente.get("/documentos/ABC")
    ausente = cliente.get("/documentos/DOC-000000000000")
    ok = (
        invalido.status_code == 422
        and invalido.json().get("codigo") == "entrada_invalida"
        and any(
            campo["campo"] == "documento_id" and "DOC-" in campo["problema"]
            for campo in invalido.json()["campos"]
        )
        and ausente.status_code == 404
        and ausente.json().get("codigo") == "no_encontrado"
        and "DOC-000000000000" in ausente.json().get("mensaje", "")
    )
    return ok, f"identificador inválido: {invalido.status_code}; archivo ausente: {ausente.status_code}"


def v36_metodo_incorrecto():
    respuesta = cliente.get("/consultas")
    ok = (
        respuesta.status_code == 405
        and respuesta.json().get("codigo") == "metodo_no_permitido"
        and "POST" in respuesta.headers.get("allow", "")
    )
    return ok, f"estado: {respuesta.status_code}; código: {respuesta.json().get('codigo')}; Allow: {respuesta.headers.get('allow')}"


def v36_errores_documentados():
    rutas = cliente.get("/openapi.json").json()["paths"]
    consulta = set(rutas["/consultas"]["post"]["responses"])
    carga = set(rutas["/documentos"]["post"]["responses"])
    recurso = set(rutas["/documentos/{documento_id}"]["get"]["responses"])
    referencia = {"$ref": "#/components/schemas/ErrorRespuesta"}
    casos = (
        ("/consultas", "post", ("422",)),
        ("/documentos", "post", ("400", "422")),
        ("/documentos/{documento_id}", "get", ("404", "422")),
    )
    modelos_correctos = all(
        rutas[ruta][metodo]["responses"][estado]["content"]["application/json"]["schema"] == referencia
        for ruta, metodo, estados in casos for estado in estados
    )
    ok = (
        {"200", "422"} <= consulta
        and {"201", "400", "422"} <= carga
        and {"200", "404", "422"} <= recurso
        and modelos_correctos
    )
    return ok, f"consulta: {sorted(consulta)}; carga: {sorted(carga)}; recurso: {sorted(recurso)}"


def v36_pregunta_con_espacios():
    respuesta = cliente.post("/consultas", json={"pregunta": f"  {PREGUNTA}  "})
    datos = respuesta.json()
    ok = respuesta.status_code == 200 and datos["fuentes"] == ["plan_transito.txt"]
    return ok, f"estado: {respuesta.status_code}; fuentes: {datos['fuentes']}"


def v36_documento_existente():
    nota = (DATOS / "plan_transito.txt").read_bytes()
    carga = cliente.post(
        "/documentos", files={"archivo": ("plan_transito.txt", nota, "text/plain")}
    )
    documento_id = carga.json()["documento_id"]
    respuesta = cliente.get(f"/documentos/{documento_id}")
    datos = respuesta.json()
    ok = carga.status_code == 201 and respuesta.status_code == 200 and datos == {
        "documento_id": documento_id, "fuente": "plan_transito.txt",
        "estado": "en_memoria", "fragmentos_indexados": 0,
        "revision_recuperacion": None,
    }
    return ok, f"estado: {respuesta.status_code}; fuente: {datos.get('fuente')}"


def v36_error_interno():
    cliente_500 = TestClient(app, raise_server_exceptions=False)
    marcador = "dato_sensible_de_prueba"
    salida_log = io.StringIO()
    manejador = logging.StreamHandler(salida_log)
    logger = logging.getLogger("servicio")
    original_responder = logica.responder
    original_obtener = logica.obtener_documento

    def falla(_valor):
        raise RuntimeError(marcador)

    logger.addHandler(manejador)
    try:
        logica.responder = falla
        consulta = cliente_500.post("/consultas", json={"pregunta": PREGUNTA})
        logica.obtener_documento = falla
        recurso = cliente_500.get("/documentos/DOC-deadbeef0000")
    finally:
        logica.responder = original_responder
        logica.obtener_documento = original_obtener
        logger.removeHandler(manejador)
        manejador.close()

    cuerpo_esperado = {"codigo": "error_interno", "mensaje": "Ocurrió un error inesperado."}
    ok = (
        consulta.status_code == recurso.status_code == 500
        and consulta.json() == recurso.json() == cuerpo_esperado
        and marcador not in consulta.text + recurso.text + salida_log.getvalue()
        and "DOC-deadbeef0000" not in salida_log.getvalue()
        and "RuntimeError" in salida_log.getvalue()
    )
    return ok, f"consulta: {consulta.status_code}; recurso: {recurso.status_code}; respuesta sin detalle interno: {ok}"


COMPROBACIONES = [
    ("SALUD-01", "salud del servicio en modo simulado", salud_01),
    ("DOC-01", "documentación y rutas", doc_01),
    ("DOC-02", "modelos descritos y ejemplo", doc_02),
    ("CA-01", "sin archivos: respuesta insuficiente en modo simulado", ca_01),
    ("CA-02", "pregunta vacía: HTTP 422", ca_02),
    ("V36-01", "entradas inválidas con el mismo formato", v36_entradas_invalidas),
    ("V36-02", "identificador inválido 422 y recurso ausente 404", v36_recurso_ausente),
    ("V36-03", "método incorrecto 405", v36_metodo_incorrecto),
    ("V36-04", "errores declarados en OpenAPI", v36_errores_documentados),
    ("DEMO-00", "una negación no sirve como cita", demo_negacion_no_citada),
    ("DEMO-01", "carga TXT y cita de prueba", demo_carga_y_cita),
    ("V36-05", "pregunta válida con espacios", v36_pregunta_con_espacios),
    ("V36-06", "documento existente", v36_documento_existente),
    ("DEMO-02", "pregunta fuera del material", demo_sin_respuesta),
    ("DEMO-03", "archivo vacío: HTTP 400", demo_archivo_vacio),
    ("DEMO-03B", "tabla sin columna Filtro: sin respuesta", demo_tabla_sin_encabezado),
    ("DEMO-03C", "no mezcla filas de tablas distintas", demo_tablas_mezcladas),
    ("DEMO-03D", "celda Filtro vacía: sin respuesta", demo_filtro_vacio),
    ("DEMO-04", "carga Markdown y cita de prueba", demo_markdown),
    ("DEMO-05", "otra pregunta sobre A2: sin respuesta", demo_pregunta_distinta),
    ("V36-07", "500 genérico sin filtrar detalles", v36_error_interno),
]


def comprobar() -> bool:
    cumplidas = 0
    for codigo, descripcion, comprobar in COMPROBACIONES:
        try:
            ok, evidencia = comprobar()
        except Exception as error:
            ok, evidencia = False, f"error: {type(error).__name__}({error})"
        print(f"{'PASA ' if ok else 'FALLA'} {codigo} {descripcion} -> {evidencia}")
        cumplidas += ok
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    print("Alcance: endpoints HTTP con TestClient y respuestas simuladas.")
    print("Esta corrida no verifica Gemini, Chroma ni el despliegue en Docker.")
    return cumplidas == len(COMPROBACIONES)


def ejecutar() -> bool:
    """Aísla esta corrida y devuelve la memoria y el entorno a su estado anterior."""
    global cliente
    entorno = {
        "PYTHON_DOTENV_DISABLED": "1", "API_KEY": "", "MODELO": "simulado",
        "ENTORNO": "prueba_servicio", "PERMITIR_RESPALDO": "0",
        "RAG_HABILITADO": "0", "TRAZAS_HABILITADAS": "0",
    }
    with (
        patch.dict(os.environ, entorno),
        patch.object(logica, "_documentos", {}),
        patch.object(logica, "_identificadores", {}),
        TestClient(app) as cliente,
    ):
        return comprobar()


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar() else 1)
