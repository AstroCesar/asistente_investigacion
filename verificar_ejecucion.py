"""Comprueba el recorrido de la interfaz a la API y su bitácora.

Uso: python verificar_ejecucion.py (con docker compose levantado)
"""

import re
import argparse
import json
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from escenarios import ESCENARIOS


BITACORA = Path(__file__).resolve().parent / "docs/bitacora_ajustes.md"
COLUMNAS = ("Iteración", "Qué falló", "Palanca", "Cambio", "Antes", "Después", "Decisión")
OBLIGATORIAS = {"fuera de alcance", "error esperado", "control"}
CIFRA = re.compile(r"(\d+) de (\d+)")


def escenarios_completos() -> tuple[bool, str]:
    problemas = []
    if len(ESCENARIOS) < 10:
        problemas.append(f"hay {len(ESCENARIOS)} escenarios; se piden 10")
    ids = [e.get("id") for e in ESCENARIOS]
    if len(ids) != len(set(ids)):
        problemas.append("hay identificadores repetidos")
    categorias = {e.get("categoria") for e in ESCENARIOS}
    if len(categorias) < 4:
        problemas.append(f"hay {len(categorias)} categorías; se piden 4")
    faltan = sorted(OBLIGATORIAS - categorias)
    if faltan:
        problemas.append(f"faltan categorías {faltan}")
    for e in ESCENARIOS:
        requeridas = {"id", "categoria", "descripcion", "pregunta", "estado", "contiene"}
        if e.get("categoria") == "error esperado":
            requeridas.update(("codigo", "campo"))
        else:
            requeridas.add("fuentes")
        sin_datos = sorted(requeridas - e.keys())
        if sin_datos:
            problemas.append(f"{e.get('id', 'sin id')}: faltan {sin_datos}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(ESCENARIOS)} escenarios en {len(categorias)} categorías"


def leer_bitacora() -> tuple[list[dict[str, str]], list[str]]:
    if not BITACORA.exists():
        return [], [f"no existe {BITACORA}"]
    filas = []
    problemas = []
    en_tabla = False
    for numero, linea in enumerate(BITACORA.read_text(encoding="utf-8").splitlines(), 1):
        if en_tabla and not linea.startswith("|"):
            break
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if celdas == list(COLUMNAS):
            en_tabla = True
            continue
        if not en_tabla:
            continue
        if all(re.fullmatch(r"[-:]+", c) for c in celdas):
            continue
        if len(celdas) != len(COLUMNAS):
            problemas.append(f"línea {numero}: se esperan siete columnas")
            continue
        filas.append(dict(zip(COLUMNAS, celdas)))
    if not en_tabla:
        problemas.append("falta la tabla de ajustes con siete columnas")
    return filas, problemas


def bitacora_completa() -> tuple[bool, str]:
    filas, problemas = leer_bitacora()
    if len(filas) < 2:
        problemas.append(f"hay {len(filas)} iteraciones; se piden al menos 2")
    mejoras = 0
    for fila in filas:
        numero = fila["Iteración"]
        vacias = [nombre for nombre in COLUMNAS if not fila[nombre]]
        if vacias:
            problemas.append(f"iteración {numero}: campos vacíos {vacias}")
            continue
        antes = CIFRA.fullmatch(fila["Antes"])
        despues = CIFRA.fullmatch(fila["Después"])
        if not antes or not despues:
            problemas.append(f"iteración {numero}: Antes y Después deben decir N de M")
            continue
        if (int(antes.group(1)) > int(antes.group(2)) or
                int(despues.group(1)) > int(despues.group(2))):
            problemas.append(f"iteración {numero}: una cifra supera el total")
            continue
        if fila["Decisión"] not in {"conservar", "descartar"}:
            problemas.append(f"iteración {numero}: decisión inválida")
            continue
        if (fila["Decisión"] == "conservar" and
                antes.group(2) == despues.group(2) and
                int(despues.group(1)) > int(antes.group(1))):
            mejoras += 1
    if not mejoras:
        problemas.append("ninguna mejora conservada con el mismo conjunto de escenarios")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(filas)} filas; {mejoras} mejora(s) conservada(s)"


def solucion_responde() -> tuple[bool, str]:
    problemas = []
    for nombre, base in (("interfaz", ee.INTERFAZ), ("api", ee.API)):
        try:
            respuesta = httpx2.get(base + "/salud", timeout=5)
            if respuesta.status_code != 200 or respuesta.json().get("estado") != "ok":
                problemas.append(f"{nombre}: salud inesperada ({respuesta.status_code})")
        except (httpx2.HTTPError, ValueError, AttributeError):
            problemas.append(f"{nombre}: no responde en /salud")
    if problemas:
        return False, "; ".join(problemas)
    return True, "la interfaz y la API responden en /salud"


def escenarios_cumplen(resultados=None) -> tuple[bool, str]:
    resultados = ee.correr("interfaz") if resultados is None else resultados
    fallan = [r["id"] for r in resultados if r["motivos"]]
    cifra = f"{len(resultados) - len(fallan)} de {len(resultados)}"
    if fallan:
        return False, f"{cifra}; fallan {fallan}"
    return True, f"{cifra} escenarios cumplidos"


def repetible_y_coherente(primera=None, segunda=None) -> tuple[bool, str]:
    primera = ee.correr("interfaz") if primera is None else primera
    segunda = ee.correr("interfaz") if segunda is None else segunda
    if any(r["estado"] == 0 for r in primera + segunda):
        return False, "faltó conexión en alguna corrida"
    salud = httpx2.get(ee.API + "/salud", timeout=5).json()
    comparar = ee.firma_criterios if salud.get("modelo_activo") == "real" else ee.firma
    if comparar(primera) != comparar(segunda):
        return False, "dos corridas dieron resultados distintos"
    filas, problemas = leer_bitacora()
    if problemas:
        return False, "; ".join(problemas)
    conservadas = [f for f in filas if f["Decisión"] == "conservar"]
    if not conservadas:
        return False, "la bitácora no tiene una iteración conservada"
    cifra = CIFRA.fullmatch(conservadas[-1]["Después"])
    if not cifra:
        return False, "la última cifra conservada no tiene formato N de M"
    anotado = (int(cifra.group(1)), int(cifra.group(2)))
    real = (sum(not r["motivos"] for r in primera), len(primera))
    if anotado != real:
        return False, f"la bitácora dice {anotado[0]} de {anotado[1]} y hoy da {real[0]} de {real[1]}"
    return True, f"dos corridas iguales; {real[0]} de {real[1]} como en la bitácora"


COMPROBACIONES = (
    ("EJE-1", "escenarios completos", escenarios_completos),
    ("EJE-2", "bitácora de ajustes", bitacora_completa),
    ("EJE-3", "la solución responde", solucion_responde),
    ("EJE-4", "los escenarios se cumplen", escenarios_cumplen),
    ("EJE-5", "repetible y coherente con la bitácora", repetible_y_coherente),
)


def ejecutar(salida_json=None) -> int:
    cumplidas = 0
    primera, segunda, comprobaciones = None, None, []
    for codigo, descripcion, prueba in COMPROBACIONES:
        try:
            if codigo == "EJE-4":
                primera = ee.correr("interfaz")
                bien, detalle = prueba(primera)
            elif codigo == "EJE-5":
                segunda = ee.correr("interfaz")
                bien, detalle = prueba(primera, segunda)
            else:
                bien, detalle = prueba()
        except Exception as error:
            bien, detalle = False, f"error: {type(error).__name__}: {error}"
        print(f"{'PASA ' if bien else 'FALLA'} {codigo} {descripcion} -> {detalle}")
        comprobaciones.append({"codigo": codigo, "pasa": bien, "detalle": detalle})
        cumplidas += bien
        if codigo == "EJE-3" and not bien:
            break
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    if salida_json:
        Path(salida_json).write_text(json.dumps({"cumplidas": cumplidas, "total": len(COMPROBACIONES),
            "comprobaciones": comprobaciones, "primera": primera, "segunda": segunda},
            ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if cumplidas == len(COMPROBACIONES) else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--salida-json")
    raise SystemExit(ejecutar(parser.parse_args().salida_json))
