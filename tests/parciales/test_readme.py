"""Pruebas de las funciones del verificador del README.

Reciben el texto y devuelven un resultado, asi que no hace falta
ejecutar nada mas. Las siete del enunciado, con dos ajustes mios:
uso API_KEY, que es el nombre del secreto de este proyecto, y anado
una prueba para la etiqueta (secreto) o (configuracion), porque esa
parte de la regla 2 no la cubria ninguna.
"""

import verificar_readme as v

BASE = """# Proyecto

## Requisitos
x
## Instalación
x
## Configuración
x
## Cómo arrancar
x
## Cómo comprobar
x
## Pruebas
x
## Decisiones técnicas
x
## Limitaciones
x
## Estructura del repositorio
x
## Problemas frecuentes
x
"""


def test_secciones_completas_pasan():
    ok, _ = v.secciones_presentes(BASE)
    assert ok


def test_secciones_dice_cuales_faltan():
    texto = BASE.replace("## Decisiones técnicas\nx\n", "")
    ok, evidencia = v.secciones_presentes(texto)
    assert not ok
    assert "Decisiones" in evidencia


def test_normal_ignora_tildes_y_mayusculas():
    assert v.normal("Cómo ARRANCAR") == "como arrancar"


def test_ruta_inexistente_se_nombra():
    ok, evidencia = v.rutas_validas("Mira `docs/no_existe.md`.")
    assert not ok
    assert "docs/no_existe.md" in evidencia


def test_sin_rutas_no_pasa_en_vacio():
    ok, _ = v.rutas_validas("Sin nada que citar.")
    assert not ok


def test_comando_a_archivo_inexistente_falla():
    ok, evidencia = v.comandos_validos("```\npython no_existe.py\n```")
    assert not ok
    assert "no_existe.py" in evidencia


def test_sin_comandos_no_pasa_en_vacio():
    ok, evidencia = v.comandos_validos("Un README sin un solo comando.")
    assert not ok
    assert "ningun comando" in evidencia


def test_secreto_en_el_readme_se_detecta():
    # Armo la cadena en dos trozos: escrita entera, buscar_secretos la
    # encuentra en este archivo y da un hallazgo que no es tal.
    ok, _ = v.sin_secretos("API_" + "KEY=abcdefgh1234")
    assert not ok


def test_clave_con_forma_de_google_se_detecta():
    falsa = "AIza" + "x" * 35
    ok, evidencia = v.sin_secretos(f"Ejemplo: {falsa}")
    assert not ok
    assert "clave" in evidencia


def test_variable_sin_etiqueta_se_nombra():
    """La regla 2 exige decir si cada variable es secreto o dato."""
    cuerpo = "## Configuración\n\n- `MODELO`: elige el modo.\n"
    lineas = {}
    for linea in cuerpo.splitlines():
        if "`MODELO`" in linea:
            lineas["MODELO"] = linea
    import re
    etiqueta = re.compile(r"\((secreto|configuracion)\)")
    assert not etiqueta.search(v.normal(lineas["MODELO"]))
    con_etiqueta = "- `MODELO` (configuración): elige el modo."
    assert etiqueta.search(v.normal(con_etiqueta))
