"""Una forma de error para validación, recursos ausentes y fallos internos."""

import logging

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from servicio.logica import DocumentoInvalido
from servicio.respaldo import ModeloNoDisponible


logger = logging.getLogger("servicio")
CODIGOS = {404: "no_encontrado", 405: "metodo_no_permitido"}


def error(estado: int, codigo: str, mensaje: str, *, headers=None, **extra) -> JSONResponse:
    return JSONResponse(
        status_code=estado,
        content={"codigo": codigo, "mensaje": mensaje, **extra},
        headers=headers,
    )


async def entrada_invalida(_request, exc: RequestValidationError) -> JSONResponse:
    campos = []
    for detalle in exc.errors():
        partes = [parte for parte in detalle["loc"][1:] if isinstance(parte, str)]
        campos.append({
            "campo": ".".join(partes) or "cuerpo",
            "problema": detalle["msg"],
        })
    return error(
        422,
        "entrada_invalida",
        "La petición no cumple el formato esperado.",
        campos=campos,
    )


async def documento_invalido(_request, exc: DocumentoInvalido) -> JSONResponse:
    return error(400, "archivo_invalido", str(exc))


async def modelo_no_disponible(_request, exc: ModeloNoDisponible) -> JSONResponse:
    return error(503, "modelo_no_disponible", f"El modo solicitado no está disponible: {exc}.")


async def error_http(_request, exc: StarletteHTTPException) -> JSONResponse:
    codigo = CODIGOS.get(exc.status_code, f"http_{exc.status_code}")
    return error(exc.status_code, codigo, str(exc.detail), headers=exc.headers)


async def error_interno(request, exc: Exception) -> JSONResponse:
    # Usar la plantilla de la ruta evita guardar nombres de archivo en el log.
    ruta = getattr(request.scope.get("route"), "path", "ruta_desconocida")
    logger.error("error interno en %s %s: %s", request.method, ruta, type(exc).__name__)
    return error(500, "error_interno", "Ocurrió un error inesperado.")


def registrar(app) -> None:
    app.add_exception_handler(RequestValidationError, entrada_invalida)
    app.add_exception_handler(DocumentoInvalido, documento_invalido)
    app.add_exception_handler(ModeloNoDisponible, modelo_no_disponible)
    app.add_exception_handler(StarletteHTTPException, error_http)
    app.add_exception_handler(Exception, error_interno)
