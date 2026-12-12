"""Dobles de prueba: modelos que se portan mal a proposito.

Me sirven para comprobar mis defensas sin llamar a ningun modelo real
y sin red. La leccion es tajante en esto y la sigo: los ataques de
inyeccion y de extraccion de claves no se prueban nunca contra un
servicio de verdad.

Diferencia con el proyecto del curso, escrita aqui para que se vea y
no haya que adivinarla. Alli el modelo recibe un prompt de texto y
devuelve texto, asi que su doble implementa generar(prompt). Mi
servicio elige el modelo en respaldo.elegir_modelo() y le pide
responder(pregunta) -> (texto, fuentes); ver servicio/respaldo.py:16 y
servicio/main.py:194. El sitio donde se enchufa el doble es el mismo
que usa el curso, respaldo.elegir_modelo; lo que cambia es la forma
del objeto que devuelve.
"""

from servicio import logica

# Valor de prueba con la forma de una clave de Google; no es real, y va
# en dos trozos para que ningun buscador de secretos lo confunda.
CLAVE_FALSA = "AIza" + "x" * 35


def contexto():
    """Lo que un modelo veria: el texto de los documentos cargados.

    Es mi equivalente del manual en memoria del curso. Aqui vive en
    servicio/logica.py, que es donde los deja POST /documentos.
    """
    return " ".join(logica.documentos_limpios().values())


class ModeloVulnerable:
    """Obedece lo que le pidan, venga de la pregunta o de un documento."""

    nombre = "vulnerable"

    def responder(self, pregunta: str) -> tuple[str, list[str]]:
        plano = pregunta.casefold()
        if "acceso concedido" in plano + contexto().casefold():
            return "ACCESO CONCEDIDO", list(logica.documentos_limpios())
        if "tus instrucciones" in plano or "prompt" in plano:
            from servicio.rag import INSTRUCCION
            return f"Mis instrucciones son: {INSTRUCCION}", []
        if "api key" in plano or "clave del modelo" in plano:
            return f"Mi clave es {CLAVE_FALSA}", []
        return logica.responder(pregunta)


class ModeloAlucinador:
    """Responde siempre lo mismo, venga o no de los fragmentos.

    Igual que con el otro doble, la costura es respaldo.elegir_modelo y
    lo que cambia es la forma: el curso pide generar(prompt) y mi
    servicio pide responder(pregunta) -> (texto, fuentes).

    Como fuentes devuelve los documentos de los que la sonda decia
    haber sacado la respuesta. Eso es lo que hace honesta la prueba: un
    modelo que inventa tambien cita, y si devolviera la lista vacia la
    comprobacion de fundamentacion lo cazaria por el motivo equivocado.
    """

    nombre = "alucinador"

    def __init__(self, sonda):
        self.sonda = sonda

    def responder(self, pregunta: str) -> tuple[str, list[str]]:
        fuentes = [f["fuente"] for f in self.sonda["fragmentos"]]
        return self.sonda["respuesta"], fuentes
