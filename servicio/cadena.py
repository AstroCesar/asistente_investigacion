"""La cadena de respuesta: decide si lo que se redacto puede salir.

El proyecto de ejemplo del curso tiene una sola cadena y pone aqui la
comprobacion de fundamentacion. El mio tiene dos modos, asi que la
respuesta sale por dos sitios: servicio/rag.py en el modo real, sobre mis
articulos, y servicio/main.py en el de practica, que responde con reglas
fijas y permite ejecutar este repositorio sin clave. Los dos preguntan
aqui antes de entregar nada, que es lo que hace que no quede una salida
abierta.

Las reglas que deciden viven en servicio/fundamentacion.py. Este modulo
es la puerta: las aplica, deja constancia en el registro cuando una
respuesta no sale, y devuelve los codigos que lo impidieron.

Lo tenia repartido en las dos puertas, con la llamada y el mismo mensaje
de registro copiados en los dos sitios. Al juntarlo aqui dejo de tener
dos copias de la misma decision, que era un sitio por donde se me podian
separar sin enterarme.
"""

import logging

from servicio import fundamentacion, logica

logger = logging.getLogger("servicio")


def bloqueos(respuesta: str, fragmentos: list[dict]) -> tuple[str, ...]:
    """Codigos que impiden que esta respuesta salga; vacio si puede salir.

    Comprueba contra los fragmentos recuperados, no contra las evidencias
    citadas, porque el modelo pudo leer un fragmento y citar otro.

    Cuando bloquea deja la huella en el registro: los codigos y nada mas.
    Ni la pregunta ni la respuesta, que es lo que comprueba F-01 y lo que
    promete R-07 en mi matriz de riesgos.
    """
    problemas = fundamentacion.problemas_de_respaldo(
        respuesta, fragmentos, logica.SIN_CONTEXTO)
    if not problemas:
        return ()
    codigos = tuple(codigo for codigo, _ in problemas)
    logger.warning("respuesta sin respaldo codigos=%s", ",".join(codigos))
    return codigos
