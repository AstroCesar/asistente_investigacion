"""Escribe docs/prueba_transferencia.md desde transferencia.py.

Uso:
    python registrar_transferencia.py            # resumen
    python registrar_transferencia.py --escribir # escribe el registro
Se ejecuta desde la raiz del repositorio.

Dos diferencias con el enunciado, las dos por lo mismo: ninguna de mis
lecturas estuvo cronometrada.

- Los minutos pueden ser None y entonces la meta no mira el tiempo.
- La meta tambien pide que la pasada no deje hallazgos de
  documentacion ni de entorno abiertos. Sin cronometro y sin un lector
  que pueda preguntarme, es lo unico que distingue una pasada de otra.

El registro lleva la fecha del ultimo cambio de los datos, no la del
dia en que se ejecuta el comando: si pusiera date.today(), la huella
diria que el registro esta al dia y la fecha cambiaria sola cada
mañana.
"""

import hashlib
import json
import sys
from pathlib import Path

import transferencia as t

REGISTRO = Path("docs/prueba_transferencia.md")
FECHA = "2026-12-13"


def huella():
    datos = {
        "lector": t.LECTOR,
        "pasadas": t.PASADAS,
        "observaciones": t.OBSERVACIONES,
    }
    texto = json.dumps(datos, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


def abiertas(numero):
    """Hallazgos de documentacion o entorno que dejo esa pasada."""
    return sum(
        1 for o in t.OBSERVACIONES
        if o["pasada"] == numero
        and o["causa"] in ("documentacion", "entorno")
    )


def cumple(pasada):
    if not pasada["llego_a_respuesta"]:
        return False
    if pasada["preguntas_al_autor"] > t.META["preguntas"]:
        return False
    minutos = pasada.get("minutos")
    if minutos is not None and minutos > t.META["minutos"]:
        return False
    numero = pasada.get("numero")
    if numero is None:
        return True
    return abiertas(numero) <= t.META["documentacion_abierta"]


def tiempo(pasada):
    minutos = pasada.get("minutos")
    return "sin cronometrar" if minutos is None else f"{minutos} min"


def resumen():
    lineas = []
    for p in t.PASADAS:
        veredicto = "cumple la meta" if cumple(p) else "no cumple"
        lineas.append(
            f"pasada {p['numero']}: {tiempo(p)}, "
            f"{p['preguntas_al_autor']} preguntas, "
            f"{abiertas(p['numero'])} hallazgos de documentacion, "
            f"{veredicto}"
        )
    estados = [o["estado"] for o in t.OBSERVACIONES]
    resueltas = estados.count("resuelta")
    declaradas = len(estados) - resueltas
    lineas.append(
        f"{len(t.OBSERVACIONES)} observaciones: {resueltas} "
        f"resueltas, {declaradas} declaradas"
    )
    return lineas


def escribir_registro():
    lineas = [
        "# Prueba de transferencia",
        "",
        f"Fecha: {FECHA}",
        f"Lector: {t.LECTOR}",
        "Meta: llegar a la primera respuesta sin preguntas al autor y "
        "sin dejar hallazgos de documentacion. Con lecturas "
        f"cronometradas, ademas en {t.META['minutos']} minutos o menos.",
        f"Huella del registro: {huella()}",
        "",
        "## Pasadas",
        "",
        "| Pasada | Lector | Tiempo | Preguntas al autor "
        "| Hallazgos de documentacion | Resultado |",
        "|--------|--------|--------|--------------------"
        "|----------------------------|-----------|",
    ]
    for p in t.PASADAS:
        veredicto = "cumple" if cumple(p) else "no cumple"
        lineas.append(
            f"| {p['numero']} | {p['lector']} | {tiempo(p)} | "
            f"{p['preguntas_al_autor']} | {abiertas(p['numero'])} | "
            f"{veredicto} |"
        )
    lineas += [
        "",
        "## Observaciones",
        "",
        "| ID | Pasada | Momento | Que paso | Causa | Arreglo "
        "| Estado |",
        "|----|--------|---------|----------|-------|---------"
        "|--------|",
    ]
    for o in t.OBSERVACIONES:
        lineas.append(
            f"| {o['id']} | {o['pasada']} | {o['momento']} | "
            f"{o['que_paso']} | {o['causa']} | {o['arreglo']} | "
            f"{o['estado']} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for linea in resumen():
        print(linea)
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
