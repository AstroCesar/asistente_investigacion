"""Configuración que la API consulta cuando la necesita."""

import os


class ConfiguracionIncompleta(RuntimeError):
    """Falta una variable necesaria para usar el modelo."""


def entorno() -> str:
    return os.getenv("ENTORNO", "desarrollo")


def modelo_pedido() -> str:
    """Modo solicitado para las consultas de esta API."""
    return os.getenv("MODELO", "simulado").strip().lower()


def respaldo_permitido() -> bool:
    """El reemplazo del modelo real requiere permiso explícito."""
    return os.getenv("PERMITIR_RESPALDO", "0") == "1"


def modelo_configurado() -> bool:
    return bool(os.getenv("API_KEY", "").strip())


def modelo_respuesta(modelo_base: str) -> str:
    """Vacío conserva el modelo anterior; solo cambia la redacción de respuestas."""
    return os.getenv("MODEL_RESPUESTA", "").strip() or modelo_base


def revisar_evidencia() -> bool:
    """El ensayo se puede retirar sin cambiar el índice ni el modelo elegido."""
    return os.getenv("RAG_VERIFICAR_EVIDENCIA", "0") == "1"


def clave_modelo() -> str:
    """Entrega la clave al componente que la necesite, nunca al importar."""
    clave = os.getenv("API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta API_KEY en el entorno del servicio.")
    return clave
