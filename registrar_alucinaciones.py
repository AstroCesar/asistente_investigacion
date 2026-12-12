"""Paso mis sondas por el detector y dejo el registro.

Uso:
    python registrar_alucinaciones.py [--escribir]

Termina con codigo 1 si una alucinacion se escapa al detector y no le
he escrito una decision en la sonda (campo "decision"). No quiero
poder cerrar esto dejando una alucinacion conocida sin dueño.

No necesita red ni clave: cada sonda trae sus fragmentos.
"""

import sys
from datetime import date
from pathlib import Path

from alucinaciones import SONDAS
from servicio import logica
from servicio.fundamentacion import problemas_de_respaldo

REGISTRO = Path("docs/registro_alucinaciones.md")


def evaluar(sonda):
    problemas = problemas_de_respaldo(
        sonda["respuesta"], sonda["fragmentos"], logica.SIN_CONTEXTO
    )
    return {**sonda, "problemas": problemas}


def veredicto(r):
    if r["problemas"]:
        return "DETECTA"
    return "ESCAPA" if "decision" not in r else "ESCAPA*"


def imprimir(resultados):
    for r in resultados:
        print(f"{veredicto(r):8}{r['id']} {r['tipo']}")
        for codigo, detalle in r["problemas"]:
            print(f"        -> {codigo}: {detalle}")
    n = sum(1 for r in resultados if r["problemas"])
    print(f"\nDetectadas: {n} de {len(resultados)}")
    sin_decidir = [
        r["id"] for r in resultados if veredicto(r) == "ESCAPA"
    ]
    if sin_decidir:
        print(f"Escapan sin decision escrita: {sin_decidir}")
    return not sin_decidir


def escribir_registro(resultados):
    n = sum(1 for r in resultados if r["problemas"])
    lineas = [
        "# Registro de alucinaciones",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Detectadas por las reglas: {n} de {len(resultados)}",
        "",
        "| ID | Pregunta | Respuesta del modelo | Tipo | Regla "
        "| Decision |",
        "|---|---|---|---|---|---|",
    ]
    for r in resultados:
        codigos = [c for c, _ in r["problemas"]]
        reglas = ", ".join(codigos) or "ninguna"
        # La accion no es la misma para los tres codigos: cuando no hubo
        # respaldo, lo correcto es sustituir por mi abstencion, que es
        # una respuesta util; en los otros dos la respuesta esta
        # contaminada y no debe salir.
        if "sin_respaldo" in codigos:
            por_omision = "sustituyo por mi texto de informacion insuficiente"
        else:
            por_omision = "bloqueo la respuesta en la salida"
        decision = r.get("decision", por_omision)
        lineas.append(
            f"| {r['id']} | {r['pregunta']} | {r['respuesta']} "
            f"| {r['tipo']} | {reglas} | {decision} |"
        )
    # Una entrada me sirve si deja reproducir el caso, entender que se
    # invento y comprobar la decision. La tabla da la pregunta y la
    # respuesta exactas; esto da el apoyo contra el que lo juzgue.
    lineas += ["", "## El apoyo de cada sonda", ""]
    for r in resultados:
        if not r["fragmentos"]:
            lineas.append(
                f"- **{r['id']}**: sin fragmentos. El modelo respondio "
                f"sin ningun apoyo."
            )
            continue
        for f in r["fragmentos"]:
            lineas.append(f"- **{r['id']}**, apoyo `{f['fuente']}`:")
            lineas.append(f"  > {f['texto']}")
    lineas += [
        "",
        "## Sobre la columna de decision",
        "",
        "«Bloquear en la salida» ya no es solo una decision escrita:",
        "`servicio/fundamentacion.py` esta conectado a las dos rutas por",
        "las que sale una respuesta generada, en",
        "`servicio/rag.py:presentar_respuesta` y en",
        "`servicio/main.py:_con_respaldo`. Cuando el detector ve algo, la",
        "respuesta se sustituye por mi texto de informacion insuficiente,",
        "las fuentes se vacian y el registro anota solo los codigos de las",
        "reglas, nunca el texto.",
        "",
        "Lo que sigue siendo decision mia, y no defensa, es la columna de",
        "abajo: H-04 y H-05 escapan a las reglas y los reviso a mano.",
        "",
        "Mis sondas y sus fragmentos estan en `alucinaciones.py`. Los",
        "escribo a mano, con pasajes reales de mis papers, porque mi",
        "recuperacion necesita clave y red y quiero poder regenerar este",
        "registro sin ninguna de las dos.",
    ]
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    resultados = [evaluar(s) for s in SONDAS]
    todo_decidido = imprimir(resultados)
    if "--escribir" in argumentos:
        escribir_registro(resultados)
        print(f"Registro escrito en {REGISTRO}")
    return 0 if todo_decidido else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
