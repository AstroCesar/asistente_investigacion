"""Configuración que la API consulta cuando la necesita."""

import os


class ConfiguracionIncompleta(RuntimeError):
    """Falta una variable necesaria para usar el modelo."""


def entorno() -> str:
    return os.getenv("ENTORNO", "desarrollo")


def modelo_configurado() -> bool:
    return bool(os.getenv("API_KEY", "").strip())


def clave_modelo() -> str:
    """Entrega la clave al componente que la necesite, nunca al importar."""
    clave = os.getenv("API_KEY", "").strip()
    if not clave:
        raise ConfiguracionIncompleta("Falta API_KEY en el entorno del servicio.")
    return clave
