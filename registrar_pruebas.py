"""Ejecuta los casos por HTTP y guarda una fila por petición en Markdown."""

import json
import sys
from datetime import date
from pathlib import Path

import httpx2

from casos import CASOS, ejecutar_caso


RUTA = Path(__file__).resolve().parent / "docs" / "registro_pruebas.md"
ESTADOS_OBLIGATORIOS = (404, 405, 422)
COLUMNAS = ("Caso", "Descripción", "Petición", "Esperado", "Obtenido", "Resultado")


def verificar_cobertura(casos):
    errores = []
    validos = [caso for caso in casos if caso["id"].startswith("V-")]
    invalidos = [caso for caso in casos if caso["id"].startswith("I-")]
    if len(validos) < 3:
        errores.append(f"hay {len(validos)} casos válidos y se piden 3")
    if len(invalidos) < 5:
        errores.append(f"hay {len(invalidos)} casos inválidos y se piden 5")
    esperados = {caso["estado"] for caso in invalidos}
    for estado in ESTADOS_OBLIGATORIOS:
        if estado not in esperados:
            errores.append(f"ningún caso inválido espera el estado {estado}")
    return errores


def describir(caso):
    texto = f"{caso['metodo']} {caso['ruta']}"
    if "archivo" in caso:
        texto += " archivo=" + caso.get("nombre_archivo", Path(caso["archivo"]).name)
    elif "contenido" in caso:
        texto += " " + caso["contenido"]
    elif "json" in caso:
        texto += " " + json.dumps(caso["json"], ensure_ascii=False)
    corto = texto if len(texto) <= 60 else texto[:57] + "..."
    return corto.replace("|", "/").replace("\n", " ")


def registrar(base_url):
    filas = []
    with httpx2.Client(base_url=base_url, timeout=10) as cliente:
        salud = cliente.get("/salud")
        if salud.status_code != 200:
            raise RuntimeError(f"/salud respondió {salud.status_code}")
        for caso in CASOS:
            ok, estado, _ = ejecutar_caso(cliente, caso)
            filas.append((caso, ok, estado))

    cumplidos = sum(ok for _, ok, _ in filas)
    lineas = [
        "# Registro de pruebas de la API",
        f"Fecha: {date.today()}",
        "",
        f"Servicio probado: {base_url} (cliente: httpx2)",
        "",
        f"Resultado: {cumplidos} de {len(filas)} casos cumplidos",
        "",
        "| " + " | ".join(COLUMNAS) + " |",
        "|" + "---|" * len(COLUMNAS),
    ]
    for caso, ok, estado in filas:
        veredicto = "PASA" if ok else "FALLA"
        lineas.append(
            f"| {caso['id']} | {caso['descripcion']} | {describir(caso)} "
            f"| {caso['estado']} | {estado} | {veredicto} |"
        )
    RUTA.parent.mkdir(parents=True, exist_ok=True)
    RUTA.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return cumplidos, len(filas)


if __name__ == "__main__":
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    errores = verificar_cobertura(CASOS)
    for error in errores:
        print("ERROR:", error)
    if errores:
        sys.exit(1)
    try:
        cumplidos, total = registrar(base)
    except httpx2.RequestError:
        sys.exit(f"No se pudo conectar con {base}. Comprueba que el servicio esté activo.")
    except RuntimeError as error:
        sys.exit(str(error))
    print(f"Registro escrito en docs/registro_pruebas.md: {cumplidos} de {total} casos")
    sys.exit(0 if cumplidos == total else 1)
