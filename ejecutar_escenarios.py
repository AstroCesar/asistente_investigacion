"""Mide la consulta por interfaz y API con las dos notas simuladas del proyecto.

Uso: python ejecutar_escenarios.py [--destino interfaz|api] [--dos-veces]
La carga previa va por POST /documentos porque la interfaz aún no tiene carga.
"""

import argparse
import os
import time
from pathlib import Path

import httpx2

from escenarios import ESCENARIOS


RAIZ = Path(__file__).resolve().parent
API = os.getenv("API_URL_EXTERNA", "http://127.0.0.1:8000")
INTERFAZ = os.getenv("INTERFAZ_URL_EXTERNA", "http://127.0.0.1:8080")
NOTAS = (
    RAIZ / "docs/datos_prueba/plan_transito.txt",
    RAIZ / "docs/datos_prueba/registro_sesion.md",
)


def preparar() -> str | None:
    """Carga solo las notas inventadas; no toca el catálogo personal."""
    try:
        for ruta in NOTAS:
            with ruta.open("rb") as archivo:
                respuesta = httpx2.post(
                    API + "/documentos",
                    files={"archivo": (ruta.name, archivo, "text/plain")},
                    timeout=90,
                )
            if respuesta.status_code != 201:
                return f"carga de {ruta.name}: HTTP {respuesta.status_code}"
    except (OSError, httpx2.RequestError) as error:
        return f"no se pudo preparar la prueba: {type(error).__name__}"
    return None


def enviar(destino: str, pregunta: str):
    if destino == "interfaz":
        return httpx2.get(INTERFAZ + "/preguntar", params={"texto": pregunta}, timeout=90)
    return httpx2.post(API + "/consultas", json={"pregunta": pregunta}, timeout=90)


def evaluar(escenario: dict, respuesta) -> tuple[list[str], dict]:
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(f"HTTP {respuesta.status_code}; esperado {escenario['estado']}")
    try:
        cuerpo = respuesta.json()
    except ValueError:
        return motivos + ["la respuesta no es JSON"], {}
    if not isinstance(cuerpo, dict):
        return motivos + ["la respuesta no es un objeto JSON"], {}

    if escenario["estado"] == 200:
        texto, fuentes = cuerpo.get("respuesta"), cuerpo.get("fuentes")
        if not isinstance(texto, str):
            motivos.append("falta respuesta de texto")
        else:
            for esperado in escenario["contiene"]:
                if esperado not in texto:
                    motivos.append(f"falta {esperado!r} en respuesta")
            for prohibido in escenario.get("no_contiene", []):
                if prohibido in texto:
                    motivos.append(f"aparece {prohibido!r} en respuesta")
        if not isinstance(fuentes, list) or not all(isinstance(f, str) for f in fuentes):
            motivos.append("fuentes no es una lista de textos")
        elif sorted(fuentes) != sorted(escenario["fuentes"]):
            motivos.append(f"fuentes {fuentes!r}; esperadas {escenario['fuentes']!r}")
    else:
        if cuerpo.get("codigo") != escenario["codigo"]:
            motivos.append(f"código de error {cuerpo.get('codigo')!r}; esperado {escenario['codigo']!r}")
        campos = cuerpo.get("campos")
        if not isinstance(campos, list) or escenario["campo"] not in [
            campo.get("campo") for campo in campos if isinstance(campo, dict)
        ]:
            motivos.append(f"el error no identifica el campo {escenario['campo']!r}")
    return motivos, cuerpo


def correr(destino: str) -> list[dict]:
    problema_preparacion = preparar()
    resultados = []
    for escenario in ESCENARIOS:
        pausa = max(0, min(30, float(os.getenv("ESCENARIOS_PAUSA_SEGUNDOS", "0"))))
        if pausa:
            time.sleep(pausa)
        inicio = time.perf_counter()
        estado, cuerpo = 0, {}
        if problema_preparacion:
            motivos = [problema_preparacion]
        else:
            try:
                respuesta = enviar(destino, escenario["pregunta"])
                estado = respuesta.status_code
                motivos, cuerpo = evaluar(escenario, respuesta)
            except httpx2.RequestError as error:
                motivos = [f"sin respuesta: {type(error).__name__}"]
        resultados.append({
            "id": escenario["id"], "categoria": escenario["categoria"],
            "descripcion": escenario["descripcion"], "estado": estado,
            "ms": round((time.perf_counter() - inicio) * 1000),
            "motivos": motivos, "cuerpo": cuerpo,
        })
    return resultados


def imprimir(resultados: list[dict]) -> int:
    for resultado in resultados:
        marca = "PASA " if not resultado["motivos"] else "FALLA"
        print(f"{marca} {resultado['id']} {resultado['categoria']:<16} "
              f"{resultado['estado']:>3} {resultado['ms']:>4} ms  {resultado['descripcion']}")
        for motivo in resultado["motivos"]:
            print("      ->", motivo)
    cumplidos = sum(not resultado["motivos"] for resultado in resultados)
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos


def firma(resultados: list[dict]) -> list[tuple]:
    """Compara también respuestas y fuentes, sin tiempos ni IDs de carga."""
    return [
        (r["id"], r["estado"], tuple(r["motivos"]),
         r["cuerpo"].get("respuesta"), tuple(sorted(r["cuerpo"].get("fuentes") or [])),
         r["cuerpo"].get("codigo"), str(r["cuerpo"].get("campos")))
        for r in resultados
    ]


def firma_criterios(resultados: list[dict]) -> list[tuple]:
    """Compara los criterios medidos, sin exigir idéntica prosa a un modelo real."""
    return [(r['id'], r['estado'], tuple(r['motivos']),
             tuple(sorted(r['cuerpo'].get('fuentes') or [])),
             r['cuerpo'].get('codigo'), str(r['cuerpo'].get('campos')))
            for r in resultados]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", choices=("interfaz", "api"), default="interfaz")
    parser.add_argument("--dos-veces", action="store_true")
    args = parser.parse_args()
    primera = correr(args.destino)
    cumplidos = imprimir(primera)
    estable = True
    if args.dos_veces:
        segunda = correr(args.destino)
        conectadas = all(r["estado"] != 0 for r in primera + segunda)
        activo = httpx2.get(API + "/salud", timeout=5).json().get("modelo_activo")
        comparar = firma_criterios if activo == "real" else firma
        estable = conectadas and comparar(primera) == comparar(segunda)
        if not conectadas:
            print("Segunda corrida: no se puede comparar sin conexión")
        else:
            print("Segunda corrida:", "mismos resultados" if estable else "RESULTADOS DISTINTOS")
    return 0 if cumplidos == len(ESCENARIOS) and estable else 1


if __name__ == "__main__":
    raise SystemExit(main())
