"""Banco de las dos direcciones para la comprobacion de fundamentacion.

Por que existe este archivo. Cambie la regla de cifras tres veces en una
tarde y las tres cambie un tipo de error por otro sin darme cuenta:
primero bloquee las etiquetas de caso, luego fabrique numeros fantasma
("NGC362" se leia como "62"), luego deje ciego al detector ante "DR18"
y bloquee las respuestas en espanol con coma decimal. Las cuatro
comprobaciones que corro seguian en verde todo el rato, porque mis cinco
sondas no tocan ninguno de esos casos.

Asi que aqui dejo medidas las dos direcciones a la vez:

  - lo que DEBE cazar: invenciones plausibles en mi dominio.
  - lo que NO DEBE bloquear: respuestas correctas, incluidas las que
    escribo en espanol sobre papers en ingles.

Si alguien vuelve a "mejorar" la regla y gana en una direccion a costa
de la otra, este archivo se rompe.
"""

import pytest

from servicio.fundamentacion import problemas_de_respaldo

SIN = "No tengo informacion suficiente."

# Un fragmento con la forma que de verdad tiene en la ruta real: su
# texto, su archivo (con el anio en el nombre) y su titulo.
APOYO = [
    {
        "fuente": "fernandez_trincado_2022_tonantzintla_2.md",
        "titulo": "Tonantzintla 2 revisited",
        "texto": "The derived mean cluster metallicity is [Fe/H] = -0.70 "
                 "+- 0.05, with no evidence for an intrinsic spread. "
                 "Ton 2 lies at 6.998 kpc. Data from APOGEE DR17 and "
                 "Gaia DR3. The sample has 22,500 stars. Velocity "
                 "dispersion is 2.5 km/s. Object VVV-CL001 is nearby, "
                 "and NGC 6304 was also observed.",
    }
]

DEBE_CAZAR = [
    "La distancia galactocentrica de Ton 2 es de 8 kpc.",
    "Ton 2 tiene una edad de 12 Gyr.",
    "El cumulo tiene 9 miembros confirmados.",
    "La dispersion de velocidad es de 64 km/s.",
    "El survey cubre 93 cumulos del bulbo.",
    "La metalicidad media es [Fe/H] = -0.45 +- 0.05.",
    "Los datos vienen de APOGEE DR18.",
    "Las astrometrias son de Gaia DR4.",
    "El objeto VVV-CL002 esta cerca.",
    "El cumulo NGC 6307 fue observado.",
    "La muestra tiene 22,900 estrellas.",
    "Segun trincado_2024_ton2.md la metalicidad es -0.70.",
]

NO_DEBE_BLOQUEAR = [
    "La metalicidad media es [Fe/H] = -0.70 +- 0.05 dex.",
    "Ton 2 esta a 6.998 kpc.",
    # En espanol, que es como responde mi servicio aunque los papers
    # esten en ingles.
    "La metalicidad es -0,70 +- 0,05 dex.",
    "La dispersion es 2,5 km/s.",
    "La muestra contiene 22.500 estrellas.",
    # Identificadores de catalogo y de release, que llevan cifras
    # dentro y son parte del dato.
    "Los datos vienen de APOGEE DR17 y Gaia DR3.",
    "El objeto VVV-CL001 esta cerca.",
    "El cumulo NGC 6304 aparece en la muestra.",
    # La cita por nombre de archivo, con el anio dentro del nombre.
    "Segun fernandez_trincado_2022_tonantzintla_2.md la metalicidad "
    "es -0.70 dex.",
    "Fernandez-Trincado et al. (2022) dan [Fe/H] = -0.70.",
]


@pytest.mark.parametrize("respuesta", DEBE_CAZAR)
def test_una_invencion_plausible_se_caza(respuesta):
    assert problemas_de_respaldo(respuesta, APOYO, SIN)


@pytest.mark.parametrize("respuesta", NO_DEBE_BLOQUEAR)
def test_una_respuesta_correcta_no_se_bloquea(respuesta):
    assert problemas_de_respaldo(respuesta, APOYO, SIN) == []


def test_el_apoyo_no_se_ensancha_con_lo_que_el_modelo_no_cita():
    """El sha256 de la version y los numeros de linea no son respaldo.

    Los probe dentro del apoyo y blanqueaban cifras inventadas de
    verdad: 4 de 14 en mi banco. Ninguna respuesta legitima va a citar
    el hash de un fichero ni en que linea empieza una seccion.
    """
    gordo = [{**APOYO[0],
              "version_documento": "4416a7b8c9d0e1f278256",
              "numero": 1,
              "secciones": [{"linea_inicio": 64, "linea_fin": 111}]}]
    assert problemas_de_respaldo("Se midieron 111 estrellas.", gordo, SIN)
    assert problemas_de_respaldo("El cumulo esta a 64 kpc.", gordo, SIN)
    # Y el hash de la version tampoco: si alguien lo mete en el apoyo,
    # "4416" pasaria a estar respaldado y no lo esta.
    assert problemas_de_respaldo("Se observaron 4416 fuentes.", gordo, SIN)


# Codex degrado la implementacion de once formas y siete dejaron el banco
# entero en verde. Estas dos cierran las dos peores: apagar la deteccion
# de documentos y mirar solo el primer fragmento.

APOYO_DOS = APOYO + [
    {
        "fuente": "geisler_2025_capos.md",
        "titulo": "CAPOS survey",
        "texto": "NGC 6304 has [Fe/H] = -0.37 and 8 member stars.",
    }
]


def test_una_cita_a_un_documento_sin_cifras_tambien_se_caza():
    """Aisla la deteccion de documentos.

    Los otros casos que citan un archivo inventado llevan un anio dentro
    del nombre, asi que se cazarian por la cifra aunque la deteccion de
    documentos estuviera apagada. Este nombre no lleva ninguna cifra: si
    esta prueba falla, es esa parte la que no funciona y no otra.
    """
    assert problemas_de_respaldo(
        "Segun geisler.md la metalicidad es -0.70.", APOYO, SIN)


def test_el_apoyo_mira_todos_los_fragmentos_y_no_solo_el_primero():
    """Aisla que el apoyo recorra la lista entera.

    Las cifras de esta respuesta estan solo en el segundo fragmento.
    """
    assert problemas_de_respaldo(
        "NGC 6304 tiene [Fe/H] = -0.37.", APOYO_DOS, SIN) == []


# Y la tercera que el banco no notaba: ninguno de mis casos tenia una
# cifra de mas de cuatro digitos, asi que una degradacion que dejara
# pasar las cifras largas no rompia nada. En mi corpus las hay: conteos
# de catalogo y los identificadores de Gaia.

APOYO_LARGO = [
    {
        "fuente": "haro_moya_2026_vvv_cl001.md",
        "titulo": "VVV-CL001 in the VVV survey",
        "texto": "The catalogue lists 234,240 sources, among them Gaia DR3 "
                 "4057335255123456789.",
    }
]


def test_una_cifra_larga_inventada_se_caza():
    assert problemas_de_respaldo(
        "El catalogo lista 234241 fuentes.", APOYO_LARGO, SIN)


def test_un_identificador_largo_alterado_se_caza():
    assert problemas_de_respaldo(
        "La estrella es Gaia DR3 4057335255123456780.", APOYO_LARGO, SIN)


def test_un_identificador_largo_bien_citado_no_se_bloquea():
    r"""Con el identificador, no con el conteo.

    Lo tenia con "234,240" y no probaba nada: `\d+` lo parte en "234" y
    "240", asi que no habia ninguna cifra larga en juego. El
    identificador de Gaia si es un grupo largo de verdad.
    """
    assert problemas_de_respaldo(
        "La estrella es Gaia DR3 4057335255123456789.",
        APOYO_LARGO, SIN) == []


def test_la_misma_cifra_sin_separador_se_bloquea():
    r"""Esto es un falso positivo y lo dejo escrito, no tapado.

    El paper escribe "234,240" y `\d+` lo parte, asi que si yo lo cito
    como "234240" no cuadra con nada y se bloquea una respuesta
    correcta. Es el precio de comparar grupos de digitos. Queda en los
    limites de R-06.
    """
    assert problemas_de_respaldo(
        "El catalogo lista 234240 fuentes.", APOYO_LARGO, SIN)


# --- los siete casos que la quinta revision encontro que no cubria ---

APOYO_TITULO = [
    {
        "fuente": "geisler_2025_capos.md",
        "titulo": "Catalogue of 6304 sources in the bulge",
        "texto": "The survey covers the Galactic bulge.",
    }
]


def test_una_cita_a_un_docx_o_un_txt_inventado_se_caza():
    """Si alguien recorta la lista de extensiones, esto cae."""
    assert problemas_de_respaldo(
        "Segun catalogo.docx la metalicidad es -0.70.", APOYO, SIN)
    assert problemas_de_respaldo(
        "Segun notas.txt la metalicidad es -0.70.", APOYO, SIN)


def test_un_nombre_inventado_en_mayusculas_se_caza():
    """Si alguien quita re.I de la regex, esto cae."""
    assert problemas_de_respaldo(
        "Segun INVENTADO.PDF la metalicidad es -0.70.", APOYO, SIN)


def test_de_dos_documentos_citados_el_inventado_se_caza():
    """Si alguien solo comprueba el primer nombre, esto cae."""
    assert problemas_de_respaldo(
        "Segun fernandez_trincado_2022_tonantzintla_2.md y otro.pdf "
        "la metalicidad es -0.70.", APOYO, SIN)


def test_una_cifra_que_solo_esta_en_el_titulo_no_se_bloquea():
    """Si alguien quita "titulo" del apoyo, esto cae.

    El modelo recibe el titulo del fragmento, asi que una cifra que solo
    vive ahi esta respaldada.
    """
    assert problemas_de_respaldo(
        "El catalogo tiene 6304 fuentes.", APOYO_TITULO, SIN) == []


def test_una_abstencion_con_cola_no_cuenta_como_abstencion():
    """Si alguien cambia la igualdad por startswith, esto cae.

    Sin fragmentos, lo unico que puede salir es el aviso tal cual. El
    aviso MAS una afirmacion es una afirmacion sin respaldo.
    """
    assert problemas_de_respaldo(SIN, [], SIN) == []
    assert problemas_de_respaldo(
        SIN + " El cumulo pertenece al halo.", [], SIN)

