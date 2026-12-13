"""Rutas HTTP para cargar documentos y consultar el catálogo activo."""

import logging
import os
from typing import Annotated

from fastapi import FastAPI, File, HTTPException, Path, UploadFile
from fastapi.responses import JSONResponse

from servicio import cadena, config, logica, respaldo, seguridad, trazas
from servicio.errores import registrar
from servicio.fallos_proveedor import motivo_fallo
from servicio.esquemas import Consulta, DocumentoCargado, ErrorRespuesta, Respuesta, Salud


app = FastAPI(
    title="Asistente de investigación",
    version="0.2.0",
    description=(
        "Prototipo RAG: en modo real indexa TXT y Markdown en Chroma, "
        "recupera pasajes del catálogo activo y consulta Gemini con citas. "
        "Los modos simulado y respaldo conservan las preguntas de práctica."
    ),
)
registrar(app)

logger = logging.getLogger("servicio")


ERROR_400 = {"model": ErrorRespuesta, "description": "Archivo inválido."}
ERROR_404 = {"model": ErrorRespuesta, "description": "El documento no existe."}
ERROR_422 = {"model": ErrorRespuesta, "description": "Entrada inválida."}


@app.get(
    "/salud", response_model=Salud, response_model_exclude_none=True, tags=["sistema"], summary="Comprobar el servicio",
    responses={503: {"description": "El modo real solicitado no está disponible."}},
)
def salud():
    try:
        activo = respaldo.elegir_modelo().nombre
    except respaldo.ModeloNoDisponible as error:
        return JSONResponse(
            status_code=503,
            content={
                "estado": "error", "modelo_activo": "ninguno", "motivo": str(error),
                "entorno": config.entorno(),
                "modelo": "configurado" if config.modelo_configurado() else "sin clave",
            },
        )
    return Salud(
        estado="ok",
        modelo_activo=activo,
        catalogo=os.getenv("RAG_CATALOGO", "ensayo") if activo == "real" else None,
        entorno=config.entorno(),
        modelo="configurado" if config.modelo_configurado() else "sin clave",
    )


@app.post(
    "/documentos",
    response_model=DocumentoCargado,
    status_code=201,
    tags=["documentos"],
    summary="Cargar un documento de texto",
    responses={400: ERROR_400, 422: ERROR_422},
)
def cargar_documento(
    archivo: UploadFile = File(description="Archivo TXT o Markdown guardado en UTF-8, preparado por la persona.")
):
    """Indexa el texto en modo real; en práctica conserva la carga temporal."""
    activo = respaldo.elegir_modelo()
    if activo.nombre == "real":
        from servicio.rag import catalogo
        try:
            datos = catalogo().guardar(archivo.filename, archivo.file.read())
        except logica.DocumentoInvalido:
            raise
        except Exception as error:
            raise respaldo.ModeloNoDisponible("no se pudo indexar el archivo; revisa conexión y cuota") from error
        return DocumentoCargado(**datos)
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
    if respaldo.elegir_modelo().nombre == "real":
        from servicio.rag import catalogo
        documento = catalogo().obtener(documento_id)
    else:
        documento = logica.obtener_documento(documento_id)
    if documento is None:
        raise HTTPException(status_code=404, detail=f"No encuentro el documento {documento_id}.")
    return DocumentoCargado(**documento)


@app.post(
    "/consultas",
    response_model=Respuesta,
    response_model_exclude_none=True,
    tags=["consultas"],
    summary="Consultar los archivos cargados",
    responses={422: ERROR_422, 503: {"model": ErrorRespuesta, "description": "Modo real no disponible."}},
)
def consultar(consulta: Consulta):
    """Consulta los pasajes del catálogo o las reglas de práctica según el modo activo."""
    # Punto de control 1: la pregunta, antes que nada. Va aquí y no
    # dentro de _consultar porque trazas.consulta() ya escribe la
    # pregunta en disco, y una pregunta rechazada no debería llegar a
    # escribirse. Registro la regla y la longitud, nunca el texto.
    regla = seguridad.detectar_inyeccion(consulta.pregunta)
    if regla:
        logger.warning("pregunta rechazada regla=%s longitud=%d", regla, len(consulta.pregunta))
        return Respuesta(respuesta=seguridad.RECHAZO, fuentes=[])
    with trazas.consulta(consulta.pregunta):
        resultado = _con_respaldo(_limpiar_salida(_consultar(consulta)))
        trazas.anotar("respuesta_api", resultado.model_dump(exclude_none=True))
        return resultado


def _limpiar_salida(resultado: Respuesta) -> Respuesta:
    """Punto de control 3: lo que sale, justo antes de devolverlo.

    Limpio la respuesta y también el extracto de cada evidencia: una
    orden escondida en un fragmento saldría por ahí aunque el texto de
    la respuesta esté limpio (servicio/rag.py:226).
    """
    internos = seguridad.lo_interno()
    cambios = {"respuesta": seguridad.limpiar_salida(resultado.respuesta, internos=internos)}
    if resultado.evidencias:
        cambios["evidencias"] = [
            {**e, "extracto": seguridad.limpiar_salida(e["extracto"], internos=internos)}
            if "extracto" in e else e
            for e in resultado.evidencias
        ]
    return resultado.model_copy(update=cambios)


def _con_respaldo(resultado: Respuesta) -> Respuesta:
    """Punto de control 4: ninguna respuesta sin algo que la sostenga.

    La ruta real ya pasa por servicio/rag.py:presentar_respuesta, que
    hace esta misma comprobacion contra los fragmentos recuperados, y
    la reconozco porque trae evidencias. Esta puerta es la otra: las
    respuestas de los modelos que no son el real salen por aqui y no
    pasan por alli.

    Va despues de _limpiar_salida, no antes, para comprobar el texto
    que de verdad saldria. Eso vale para esta puerta. En la ruta real
    el orden es el contrario: presentar_respuesta comprueba antes de
    que main.py limpie. Lo dejo escrito porque la leccion pide el otro
    orden; el efecto practico es nulo porque limpiar_salida solo
    sustituye texto interno por una marca y nunca agrega una
    afirmacion, pero no quiero un comentario que diga lo que no es.
    """
    if resultado.evidencias is not None:
        return resultado
    documentos = logica.documentos_limpios()
    fragmentos = [{"fuente": f, "texto": documentos[f]}
                  for f in resultado.fuentes if f in documentos]
    if not cadena.bloqueos(resultado.respuesta, fragmentos):
        return resultado
    return Respuesta(respuesta=logica.SIN_CONTEXTO, fuentes=[])


def _consultar(consulta: Consulta):
    activo = respaldo.elegir_modelo()
    if activo.nombre == "real":
        from servicio.rag import catalogo
        try:
            return Respuesta(**catalogo().consultar(consulta.pregunta))
        except Exception as error:
            raise respaldo.ModeloNoDisponible(motivo_fallo(error)) from error
    texto, fuentes = activo.responder(consulta.pregunta)
    return Respuesta(respuesta=texto, fuentes=fuentes)
