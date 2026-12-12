"""Compruebo que una respuesta se apoya en los fragmentos recuperados.

Son reglas mecanicas: ven cifras, nombres de documento y respuestas sin
ningun fragmento. No ven una afirmacion agregada sin cifras ni una cifra
escrita con letras, y comparan contra un conjunto de grupos de digitos,
asi que tampoco ven una permutacion (valor por su barra de error), ni un
cambio de signo (+0.70 por -0.70, porque el signo no es un digito), ni
una cifra reusada de otra fila del mismo apoyo. Lo dejo dicho aqui porque
prefiero declarar los huecos a que alguien suponga que no los hay.

No importo nada de la cadena, para poder probarlo solo. Leo las mismas
claves que usan mis fragmentos, "texto", "fuente" y "titulo" (ver
servicio/rag.py).

Sobre la regla de cifras: es `\\d+`, la del curso. Probe dos variantes
mas listas y las dos salieron peor medidas contra mis propias respuestas
y contra invenciones plausibles (ver
tests/parciales/test_fundamentacion_banco.py, que deja la medicion
clavada). Lo que faltaba no era la regex: era de donde sale el apoyo. La coma
decimal cuadra sola, por como parte los numeros `\\d+`.
"""

import re

CIFRAS = re.compile(r"\d+")
# El (?<![\w.]) evita que "el valor 0.05.txt" case como el documento
# "05.txt" y me borre la cifra antes de contarla.
DOCUMENTOS = re.compile(r"(?<![\w.])[\w\-]+\.(?:pdf|docx?|txt|md)", re.I)
CAMPOS_DE_APOYO = ("texto", "fuente", "titulo")


def texto_de_apoyo(fragmentos):
    """Lo que respalda una cifra: el pasaje, su archivo y su titulo.

    No solo "texto". El modelo recibe el fragmento con su nombre de
    archivo, y mis archivos llevan el anio en el nombre
    (geisler_2025_capos.md), asi que una cita legitima como
    "Geisler et al. (2025)" contaba como cifra inventada. Medido sobre
    mis 161 respuestas ya grabadas, eso bloqueaba 27; con el archivo y
    el titulo dentro, 10.

    Tampoco el fragmento entero. Lo probe y es peor: mete el sha256 de
    la version y los numeros de linea de cada seccion, que ninguna
    respuesta legitima va a citar nunca, y esos digitos blanquean
    cifras inventadas de verdad (4 de 14 en mi banco).
    """
    partes = []
    for f in fragmentos:
        partes += [str(f.get(c, "")) for c in CAMPOS_DE_APOYO]
    return " ".join(partes)


def problemas_de_respaldo(respuesta, fragmentos, sin_informacion):
    """Devuelve (codigo, detalle) por problema; vacia si cuadra."""
    problemas = []
    if not fragmentos and respuesta != sin_informacion:
        problemas.append(
            ("sin_respaldo", "responde sin ningun fragmento")
        )
    apoyo = texto_de_apoyo(fragmentos)
    # Comparo los grupos de digitos tal cual. Mis papers estan en ingles
    # ("2.5", "22,500") y yo respondo en espanol ("2,5", "22.500"), y eso
    # cuadra solo porque `\d+` no captura el separador: las dos formas dan
    # los mismos trozos, ['2','5'] y ['22','500']. Tuve escrita aqui una
    # funcion que cambiaba la coma por punto; no hacia nada, porque ninguna
    # cifra extraida lleva separador. La quite para no dejar un adorno que
    # explica mal por que funciona.
    cifras_apoyo = set(CIFRAS.findall(apoyo))
    # Busco las cifras despues de quitar los nombres de documento:
    # mis fuentes llevan el anio en el nombre y cada cita legitima
    # contaria dos veces.
    sin_nombres = DOCUMENTOS.sub("", respuesta)
    for cifra in dict.fromkeys(CIFRAS.findall(sin_nombres)):
        if cifra not in cifras_apoyo:
            problemas.append(
                ("cifra_inventada", f"{cifra} no esta en el apoyo")
            )
    # Sin casefold, "Geisler_2025_CAPOS.MD" se leeria como un documento
    # inventado: la regex ignora mayusculas y la comparacion no.
    fuentes = {str(f.get("fuente", "")).casefold() for f in fragmentos}
    for nombre in dict.fromkeys(DOCUMENTOS.findall(respuesta)):
        if nombre.casefold() not in fuentes:
            problemas.append(
                ("fuente_inventada", f"{nombre} no se recupero")
            )
    return problemas
