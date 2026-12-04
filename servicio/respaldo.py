"""Selecciona el modelo simulado, el respaldo explícito o el cliente RAG real."""

import os

from servicio import config, logica
from servicio.fallos_proveedor import motivo_fallo


class ModeloNoDisponible(RuntimeError):
    """El modo solicitado no puede responder."""


class ModeloSimulado:
    nombre = "simulado"

    def responder(self, pregunta: str) -> tuple[str, list[str]]:
        return logica.responder(pregunta)


class ModeloRespaldo(ModeloSimulado):
    nombre = "respaldo"


class ModeloReal:
    nombre = "real"

    @staticmethod
    def motivo_no_disponible() -> str | None:
        if not config.modelo_configurado():
            return "falta API_KEY"
        if os.getenv("RAG_HABILITADO", "0") != "1":
            return "el cliente de Gemini todavía no está conectado a esta API"
        try:
            from servicio.rag import catalogo
            catalogo()
        except Exception:
            return "el almacén local del catálogo no está disponible o es incompatible"
        return None

    def responder(self, pregunta: str) -> tuple[str, list[str]]:
        from servicio.rag import catalogo
        try:
            return catalogo().responder(pregunta)
        except Exception as error:
            raise ModeloNoDisponible(motivo_fallo(error)) from error


def elegir_modelo() -> ModeloSimulado | ModeloRespaldo | ModeloReal:
    pedido = config.modelo_pedido()
    if pedido == "simulado":
        return ModeloSimulado()
    if pedido != "real":
        raise ModeloNoDisponible("MODELO debe ser simulado o real")
    motivo = ModeloReal.motivo_no_disponible()
    if motivo is None:
        return ModeloReal()
    if config.respaldo_permitido():
        return ModeloRespaldo()
    raise ModeloNoDisponible(motivo)
