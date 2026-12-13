"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia
Se ejecuta desde la raiz del repositorio.

Cinco cosas difieren del enunciado, y las cinco por mi servicio:

- Mi API tiene cuatro operaciones y diez estados, no tres y seis. Entre
  ellos un 201 y un 400 que el del enunciado no tiene.
- La carga es multipart, no JSON: el generador manda el archivo y el
  curl sale con -F, no con -d.
- Los dos 503 se obtienen pidiendo el modo real sin clave. El entorno
  de cada ejemplo se pone antes de la peticion y se quita despues, asi
  que el 503 tambien es una respuesta ejecutada.
- Ejecuto todos los ejemplos primero y armo el documento despues. En el
  enunciado se ejecutan segun van apareciendo las operaciones, y eso
  obliga a que la carga salga antes que la consulta del documento por
  casualidad del orden del contrato. Aqui el orden lo manda la lista.
- Compruebo ademas que cada estado declarado tenga un ejemplo, no solo
  cada operacion. Es la parte que la leccion pide por escrito, un
  ejemplo de cada error, y que ninguna comprobacion suya mira.

El entorno de generacion se fija aqui: modo de practica, sin indice y
sin clave. Si dependiera de la ventana desde la que se ejecuta, el
mismo comando daria documentos distintos.
"""

import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = {"200": "Respuesta correcta.", "201": "Documento cargado."}
TIPOS = {"string": "texto", "integer": "numero", "boolean": "si/no",
         "array": "lista", "object": "objeto", "null": "nulo"}
# Lo que no se puede mostrar ejecutando en modo de practica. Lo digo yo
# porque el contrato no lo dice: callarlo seria dejar que quien lea
# suponga que estos ejemplos son todo lo que la API devuelve.
NO_MUESTRA = [
    "Los cuerpos que solo rellena el modo real: `catalogo` en la salud, "
    "`evidencias` con contenido y `revision_recuperacion` con contenido. "
    "Aqui salen vacios o ausentes porque el modo de practica no los "
    "produce.",
    "El limite de tamano de un archivo. No hay uno declarado en el "
    "contrato, asi que tampoco lo invento aqui.",
    "Que estado y que cuerpo llegan si la indexacion falla en modo real, "
    "por ejemplo por cuota del proveedor. Ese camino no se puede "
    "ejecutar sin gastar cuota, y un ejemplo escrito a mano es justo lo "
    "que este documento evita.",
]
ENTORNO_BASE = {
    "MODELO": "simulado",
    "RAG_HABILITADO": "0",
    "PERMITIR_RESPALDO": "0",
    "TRAZAS_HABILITADAS": "0",
    "ENTORNO": "desarrollo",
    "API_KEY": "",
}


@contextmanager
def entorno(valores):
    """Pone unas variables y devuelve el entorno como estaba."""
    previo = {n: os.environ.get(n) for n in valores}
    os.environ.update(valores)
    try:
        yield
    finally:
        for nombre, antes in previo.items():
            if antes is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = antes


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        minimo, maximo = esquema["minLength"], esquema["maxLength"]
        partes.append(f"{minimo} a {maximo} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    # OpenAPI 3.1 marca el archivo con contentMediaType; format: binary
    # es la forma anterior. Miro las dos.
    if esquema.get("format") == "binary" or "contentMediaType" in esquema:
        partes.append("archivo que se sube")
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def ruta_de(ejemplo_ruta):
    """/documentos/DOC-xxx se documenta bajo /documentos/{documento_id}."""
    if ejemplo_ruta.startswith("/documentos/"):
        return "/documentos/{documento_id}"
    return ejemplo_ruta


def ruta_real(ej, hechos):
    """La ruta de la peticion, con el identificador que dio el servicio."""
    if "usa_id_de" in ej:
        return ej["ruta"] + hechos[ej["usa_id_de"]][1]["documento_id"]
    return ej["ruta"]


def archivo_de(ej):
    """(nombre, bytes) del archivo que sube un ejemplo, si lo hay."""
    dato = ej.get("archivo")
    if dato is None:
        return None
    if isinstance(dato, str):
        return Path(dato).name, Path(dato).read_bytes()
    return dato["nombre"], dato["contenido"].encode("utf-8")


def curl(ej, ruta):
    lineas = []
    for nombre, valor in ej.get("entorno", {}).items():
        # La variable vacia se escribe "sin NOMBRE" y no "NOMBRE=".
        # buscar_secretos toma un nombre terminado en KEY seguido de
        # un valor como un secreto escrito, y tiene razon en ser
        # estricto: el que no lo escriba soy yo.
        lineas.append(f"# {nombre}={valor}" if valor else f"# sin {nombre}")
    if ej["metodo"] == "GET":
        lineas.append(f"curl -s {BASE}{ruta}")
        return "\n".join(lineas)
    orden = f"curl -s -X {ej['metodo']} {BASE}{ruta}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden += (
            " \\\n  -H \"Content-Type: application/json\" \\\n"
            f"  -d '{cuerpo}'"
        )
    elif "archivo" in ej:
        origen = ej["archivo"]
        nombre = origen if isinstance(origen, str) else origen["nombre"]
        orden += f" \\\n  -F \"archivo=@{nombre}\""
    lineas.append(orden)
    return "\n".join(lineas)


def ejecutar(cliente, ej, hechos):
    ruta = ruta_real(ej, hechos)
    archivo = archivo_de(ej)
    envio = {}
    if "json" in ej:
        envio["json"] = ej["json"]
    if archivo:
        envio["files"] = {
            "archivo": (archivo[0], archivo[1], "text/markdown")
        }
    with entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
        r = cliente.request(ej["metodo"], ruta, **envio)
    return r.status_code, r.json(), ruta


def ejecutar_todos(cliente):
    """Ejecuta los ejemplos en el orden de la lista, no del contrato."""
    hechos = {}
    for ej in EJEMPLOS:
        estado, cuerpo, ruta = ejecutar(cliente, ej, hechos)
        hechos[ej["id"]] = (estado, cuerpo, ruta)
    return hechos


def seccion_ejemplo(ej, hecho):
    estado, cuerpo, ruta = hecho
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    return [
        f"#### {ej['id']}. {ej['titulo']}",
        "",
        "```",
        curl(ej, ruta),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]


def seccion_operacion(spec, metodo, ruta, op, hechos):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parametro de ruta**",
            "",
            "| Nombre | Regla | Descripcion |",
            "|--------|-------|-------------|",
            f"| `{p['name']}` | {regla(p['schema'])} | "
            f"{p['description']} |",
            "",
        ]
    if "requestBody" in op:
        tipos = op["requestBody"]["content"]
        medio = "application/json" if "application/json" in tipos else (
            next(iter(tipos))
        )
        campos = esquema_de(spec, tipos[medio]["schema"]["$ref"])["properties"]
        etiqueta = "JSON" if medio == "application/json" else medio
        lineas += [
            f"**Cuerpo ({etiqueta})**",
            "",
            "| Campo | Regla | Descripcion |",
            "|-------|-------|-------------|",
        ]
        for nombre, e in campos.items():
            descripcion = e.get("description", e.get("title", ""))
            lineas.append(f"| `{nombre}` | {regla(e)} | {descripcion} |")
        lineas.append("")
    lineas += ["**Respuestas**", "", "| Estado | Significado |"]
    lineas.append("|--------|-------------|")
    for codigo, r in op["responses"].items():
        lineas.append(
            f"| {codigo} | {CORRECTA.get(codigo, r['description'])} |"
        )
    cuerpo = esquema_exito(spec, op)
    if cuerpo:
        lineas += [
            "",
            "**Cuerpo de la respuesta correcta**",
            "",
            "| Campo | Tipo | Descripcion |",
            "|-------|------|-------------|",
        ]
        for nombre, e in cuerpo["properties"].items():
            lineas.append(
                f"| `{nombre}` | {tipo(e)} | "
                f"{e.get('description', e.get('title', ''))} |"
            )
    lineas += ["", "**Ejemplos**", ""]
    for ej in EJEMPLOS:
        es_esta = ej["metodo"] == metodo.upper()
        if es_esta and ruta_de(ej["ruta"]) == ruta:
            lineas += seccion_ejemplo(ej, hechos[ej["id"]])
    return lineas


def tipo(esquema):
    """Tipo de un campo, con sus alternativas si el contrato da varias."""
    ramas = esquema.get("anyOf", [esquema])
    nombres = [TIPOS.get(r.get("type"), "objeto") for r in ramas]
    return " o ".join(dict.fromkeys(nombres))


def esquema_exito(spec, op):
    """Esquema del cuerpo que devuelve la operacion cuando sale bien."""
    for codigo, r in op["responses"].items():
        if not codigo.startswith("2"):
            continue
        ref = r.get("content", {}).get(
            "application/json", {}).get("schema", {}).get("$ref")
        if ref:
            return esquema_de(spec, ref)
    return None


def respuestas_con_error(spec):
    """Respuestas que devuelven el cuerpo de error comun."""
    return [
        f"{metodo.upper()} {ruta} {codigo}"
        for ruta, metodos in spec["paths"].items()
        for metodo, op in metodos.items()
        for codigo, r in op["responses"].items()
        if "ErrorRespuesta" in json.dumps(r.get("content", {}))
    ]


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    comunes = respuestas_con_error(spec)
    aparte = [
        f"{metodo.upper()} {ruta} {codigo}"
        for ruta, metodos in spec["paths"].items()
        for metodo, op in metodos.items()
        for codigo in op["responses"]
        if codigo >= "400"
        and f"{metodo.upper()} {ruta} {codigo}" not in comunes
    ]
    lineas = [
        "## Formato de los errores",
        "",
        "Tienen esta forma " + ", ".join(f"`{x}`" for x in comunes) + ".",
        "",
    ]
    if aparte:
        lineas += [
            "No la tienen " + ", ".join(f"`{x}`" for x in aparte)
            + ": informan su estado en su propio cuerpo, como se ve en "
            "el ejemplo de esa operacion.",
            "",
        ]
    lineas += [
        "Sus campos son:",
        "",
        "| Campo | Descripcion |",
        "|-------|-------------|",
    ]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e.get('description', '')} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def sin_estado(spec, hechos):
    """Estados declarados que ningun ejemplo llego a producir."""
    vistos = set()
    for ej in EJEMPLOS:
        estado = hechos[ej["id"]][0]
        vistos.add((ej["metodo"], ruta_de(ej["ruta"]), str(estado)))
    return [
        f"{metodo.upper()} {ruta} {codigo}"
        for ruta, metodos in spec["paths"].items()
        for metodo, op in metodos.items()
        for codigo in op["responses"]
        if (metodo.upper(), ruta, codigo) not in vistos
    ]


def documento(cliente, spec, hechos):
    operaciones = sum(len(m) for m in spec["paths"].values())
    lineas = [
        "# Referencia de la API",
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que el "
        "servicio devuelve. No se edita a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
        f"Estas {operaciones} operaciones son toda la API. No hay "
        "autenticacion: quien alcanza la direccion puede llamarla. "
        "No hay forma de listar ni de retirar los documentos "
        "cargados. Tampoco hay un parametro que limite una consulta a un "
        "documento "
        "concreto: se puede pedir dentro del texto de la pregunta, pero "
        "eso es una peticion al modelo y no una garantia. Los limites del "
        "proveedor no se traducen a un "
        "estado propio: cuando el modo real no puede responder, esta API devuelve un 503. Un 504 no lo produce esta API; viene del proveedor o de lo que haya por el camino.",
        "",
        "Las respuestas de abajo son las del modo de practica, sin indice "
        "y sin clave. Es lo que se obtiene al arrancar sin un archivo "
        "`.env`, porque `MODELO` vale `simulado` cuando nadie la define; "
        "la plantilla `.env.example` trae `MODELO=real`, asi que copiada "
        "tal cual el servicio pide el modo real. En practica no se "
        "rellenan `evidencias` ni `catalogo`, y por eso no aparecen en "
        "los JSON de abajo aunque el contrato los declare. Los "
        "ejemplos que llevan una linea con `MODELO=real` piden el modo "
        "real sin configurarlo, para mostrar como se ve ese fallo.",
        "",
    ]
    for ruta, metodos in spec["paths"].items():
        for metodo, op in metodos.items():
            lineas += seccion_operacion(spec, metodo, ruta, op, hechos)
    lineas += seccion_errores(spec)
    lineas += ["## Lo que este documento no muestra", ""]
    lineas += [f"- {x}" for x in NO_MUESTRA]
    lineas += [""]
    return "\n".join(lineas)


def main(argumentos):
    spec = app.openapi()
    faltan = sin_ejemplos(spec)
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    cliente = TestClient(app, raise_server_exceptions=False)
    hechos = ejecutar_todos(cliente)
    huerfanos = sin_estado(spec, hechos)
    if huerfanos:
        print("estados sin ejemplo: " + ", ".join(huerfanos))
        return 1
    texto = documento(cliente, spec, hechos)
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8")
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: "
                  "ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
