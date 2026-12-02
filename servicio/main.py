"""Rutas HTTP del prototipo. La lógica temporal vive en logica.py."""

from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Path, UploadFile

from servicio import config, logica
from servicio.errores import registrar
from servicio.esquemas import Consulta, DocumentoCargado, ErrorRespuesta, Respuesta, Salud


app = FastAPI(
    title="Asistente de investigación",
    version="0.2.0",
    description=(
        "Primera API del prototipo. Recibe TXT o Markdown y responde dos preguntas "
        "de práctica con fuente. Los archivos quedan solo en memoria por ahora; "
        "Chroma, Gemini y la persistencia se conectarán en los siguientes hitos."
    ),
)
registrar(app)


ERROR_400 = {"model": ErrorRespuesta, "description": "Archivo inválido."}
ERROR_404 = {"model": ErrorRespuesta, "description": "El documento no existe."}
ERROR_422 = {"model": ErrorRespuesta, "description": "Entrada inválida."}


@app.get("/salud", response_model=Salud, tags=["sistema"], summary="Comprobar el servicio")
def salud():
    return Salud(
        estado="ok",
        entorno=config.entorno(),
        modelo="configurado" if config.modelo_configurado() else "sin clave",
    )


@app.post(
    "/documentos",
    response_model=DocumentoCargado,
    status_code=201,
    tags=["documentos"],
    summary="Cargar una nota de texto",
    responses={400: ERROR_400, 422: ERROR_422},
)
def cargar_documento(
    archivo: UploadFile = File(description="Archivo TXT o Markdown de práctica.")
):
    """Guarda el texto en memoria durante esta ejecución; todavía no lo indexa."""
    return DocumentoCargado(**logica.guardar_documento(archivo.filename, archivo.file.read()))


@app.get(
    "/documentos/{documento_id}",
    response_model=DocumentoCargado,
    tags=["documentos"],
    summary="Ver un documento cargado",
    responses={404: ERROR_404, 422: ERROR_422},
)
def ver_documento(
    documento_id: Annotated[
        str,
        Path(
            pattern=r"^DOC-[0-9a-f]{12}$",
            description="Identificador entregado al cargar el archivo.",
            examples=["DOC-a1b2c3d4e5f6"],
        ),
    ],
):
    """Devuelve los datos de la carga, sin mostrar el texto del archivo."""
    documento = logica.obtener_documento(documento_id)
    if documento is None:
        raise HTTPException(status_code=404, detail=f"No encuentro el documento {documento_id}.")
    return DocumentoCargado(**documento)


@app.post(
    "/consultas",
    response_model=Respuesta,
    tags=["consultas"],
    summary="Consultar los archivos cargados",
    responses={422: ERROR_422},
)
def consultar(consulta: Consulta):
    """Responde solo cuando encuentra uno de los datos de práctica en un archivo cargado."""
    texto, fuentes = logica.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)
