"""Comprueba que las referencias archivo:linea de la entrega sigan ciertas.

Lo escribi porque en un solo dia se me desfasaron cuatro veces: cada vez
que anado o quito lineas en un archivo, todas las referencias a lo que
hay debajo quedan apuntando a otra cosa, y el texto sigue sonando igual
de convincente. Es el error que mas me ha costado hoy.

Reconoce dos formas en la matriz, el README y los comentarios:

    nombre_funcion (archivo.py:123)   comprueba que la 123 este DENTRO
                                      de nombre_funcion
    archivo.py:123                    comprueba que exista y este en rango

La primera es la que vale, porque si el numero se mueve pero la funcion
sigue siendo la misma, el fallo se ve y se arregla solo mirando.
"""

import io
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
REVISADOS = ["riesgos.py", "README.md", "verificar_mitigaciones.py",
             "ataques.py", "verificar_riesgos.py", "servicio/cadena.py",
             "servicio/rag.py", "servicio/main.py",
             "servicio/fundamentacion.py"]

# El README escribe `consultar` (`servicio/rag.py:802`), con comillas
# entre medias, asi que las quito antes de buscar.
CON_FUNCION = re.compile(r"(\w+)`? \(`?((?:[\w/]+/)?[\w]+\.py):(\d+)")
# La barra va en la exclusion: sin ella, servicio/main.py:177 tambien
# casaba empezando en main.py, e inventaba una referencia al main.py de la
# raiz. Lo vi al quitar las comillas invertidas de las referencias.
SUELTA = re.compile(r"(?<![\w(/])([\w/]+\.py):(\d+)")


def resolver(ruta: str) -> Path | None:
    for candidata in (RAIZ / ruta, RAIZ / "servicio" / ruta):
        if candidata.is_file():
            return candidata
    return None


def es_funcion(archivo: Path, nombre: str) -> bool:
    """¿Existe una funcion con ese nombre en el archivo?

    Lo pregunto antes de exigir la coincidencia porque la palabra que va
    delante del parentesis no siempre es un nombre de funcion: en «la
    ruta de estructura (consultas_estructura.py:124)» la palabra es
    «estructura» y no pretende ser ninguna funcion. Si no existe como
    def, me quedo con comprobar que el numero este en rango.
    """
    texto = io.open(archivo, encoding="utf-8").read()
    return re.search(rf"^\s*def {re.escape(nombre)}\(", texto, re.M) is not None


def funcion_en(archivo: Path, numero: int) -> str | None:
    """Nombre de la funcion que contiene esa linea, o None."""
    lineas = io.open(archivo, encoding="utf-8").read().splitlines()
    if not 0 < numero <= len(lineas):
        return None
    for i in range(numero - 1, -1, -1):
        texto = lineas[i]
        if texto.lstrip().startswith("def "):
            sangria = len(texto) - len(texto.lstrip())
            # Solo cuenta si la linea pedida esta mas adentro que el def,
            # o es el def mismo: si no, ya salimos de la funcion.
            objetivo = lineas[numero - 1]
            if i == numero - 1 or (len(objetivo) - len(objetivo.lstrip())) > sangria:
                return texto.strip().split("(")[0].replace("def ", "")
            return None
    return None


def main() -> int:
    problemas = []
    revisadas = 0
    for nombre in REVISADOS:
        origen = RAIZ / nombre
        if not origen.is_file():
            continue
        texto = io.open(origen, encoding="utf-8").read()
        for funcion, ruta, numero in sorted(set(CON_FUNCION.findall(texto))):
            destino = resolver(ruta)
            revisadas += 1
            if destino is None:
                problemas.append(f"{nombre}: {ruta} no existe")
                continue
            if not es_funcion(destino, funcion):
                continue
            real = funcion_en(destino, int(numero))
            if real != funcion:
                problemas.append(
                    f"{nombre}: dice «{funcion} ({ruta}:{numero})» y la "
                    f"{numero} esta en {real or 'ninguna funcion'}")
        for ruta, numero in sorted(set(SUELTA.findall(texto))):
            destino = resolver(ruta)
            revisadas += 1
            if destino is None:
                problemas.append(f"{nombre}: {ruta} no existe")
                continue
            total = len(io.open(destino, encoding="utf-8").read().splitlines())
            if not 0 < int(numero) <= total:
                problemas.append(
                    f"{nombre}: {ruta}:{numero} y el archivo tiene {total}")
    for p in problemas:
        print(f"FALLA {p}")
    print(f"{revisadas - len(problemas)} de {revisadas} referencias ciertas")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
