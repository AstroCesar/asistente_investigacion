"""Describe fallos externos sin mostrar credenciales ni mensajes del proveedor."""

import logging


def limites_cuota(error: Exception) -> list[dict]:
    datos = getattr(error, "details", {})
    if not isinstance(datos, dict):
        return []
    datos = datos.get("error", datos)
    if not isinstance(datos, dict):
        return []
    limites = []
    for detalle in datos.get("details", []):
        if isinstance(detalle, dict):
            limites.extend(v for v in detalle.get("violations", []) if isinstance(v, dict))
    return limites


def cuota_diaria(error: Exception) -> bool:
    return getattr(error, "code", None) == 429 and any(
        "perday" in str(v.get("quotaId", "")).casefold() for v in limites_cuota(error)
    )


def motivo_fallo(error: Exception) -> str:
    codigo = getattr(error, "code", None)
    logging.getLogger("servicio").warning(
        "fallo del RAG: tipo=%s; codigo=%s; cuota_diaria=%s",
        type(error).__name__, codigo if isinstance(codigo, int) else "local", cuota_diaria(error),
    )
    if cuota_diaria(error):
        embeddings = any("embed" in str(v.get("quotaMetric", "")).casefold() for v in limites_cuota(error))
        servicio = "de embeddings" if embeddings else "del proveedor"
        return (f"se agotó la cuota diaria {servicio}; el catálogo sigue guardado. "
                "Vuelve a probar cuando se restablezca la cuota")
    if codigo == 429:
        return "el proveedor está limitando las consultas; espera antes de volver a intentar"
    if codigo in {401, 403}:
        return "el proveedor rechazó el acceso; revisa la configuración de la clave y sus permisos"
    if codigo in {500, 502, 503, 504}:
        return "el proveedor no está disponible temporalmente; vuelve a intentar más tarde"
    if "timeout" in type(error).__name__.casefold():
        return "el proveedor no respondió a tiempo; vuelve a intentar más tarde"
    return "no se pudo completar la consulta; revisa el registro del servicio"
