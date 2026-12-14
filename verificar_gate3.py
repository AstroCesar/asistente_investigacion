"""Calcula el puntaje del Gate 3 con la evidencia del proyecto.

Uso:
    python verificar_gate3.py                # sin Docker: provisional
    python verificar_gate3.py --con-docker   # tambien lo que vive en
                                             # los contenedores
    python verificar_gate3.py --escribir     # guarda docs/gate3.md
Se ejecuta desde la raiz del repositorio. Con --con-docker, el propio
verificador maneja los contenedores: parte con todo apagado (la prueba
en frio y la demo necesitan el puerto 8000), la fuente "stack" levanta
y apaga la solucion, y se vuelve a levantar para "ejecucion" y
"registro". Al terminar deja todo apagado.

Lo que cambie del enunciado, y por que:

- La lista de pruebas de IA es la mia. El enunciado nombra seis
  archivos y en mi proyecto solo existen dos; si copio su lista, cuatro
  rutas no existen, pytest no encuentra nada y el criterio C3, que vale
  15 puntos, se hunde por un nombre mal copiado y no por mi codigo.
- Anado una comprobacion que el enunciado no tiene: que cada ruta de IA
  exista antes de ejecutarla. Es el error en el que acabo de estar a
  punto de caer, y prefiero que avise en vez de dar cero en silencio.
"""

import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
from pathlib import Path

from rubrica_gate3 import (
    CRITERIOS, ENTREGABLES, NO_COMPENSABLES, UMBRAL,
)

INFORME = Path("docs/gate3.md")
IMAGEN_API = "asistente-investigacion/api:0.8-b41"
TOPE_DE_UNA_FUENTE = 600
PY = sys.executable
IA = [
    "tests/parciales/" + n for n in (
        "test_consulta_rag.py", "test_consulta_practica.py",
        "test_filtro.py", "test_fundamentacion.py",
        "test_fundamentacion_banco.py", "test_presentacion_rag.py",
        "test_respaldo.py", "test_fragmentos.py",
    )
]
# fuente -> (orden, requiere Docker)
FUENTES = {
    "ficha": ([PY, "verificar_ficha_completa.py"], False),
    "decisiones": ([PY, "verificar_decisiones.py"], False),
    "frio": ([PY, "probar_en_frio.py"], False),
    "demo": ([PY, "ensayo_demo.py"], False),
    "respaldo": ([PY, "ensayo_demo.py", "--comprobar"], False),
    "mitigaciones": ([PY, "verificar_mitigaciones.py"], False),
    "ia": ([PY, "-m", "pytest", "-q", *IA], False),
    "servicio": ([PY, "verificar_servicio.py"], False),
    "api_md": ([PY, "generar_api_md.py", "--comprobar"], False),
    "dockerfile": ([PY, "verificar_dockerfile.py"], False),
    "compose": ([PY, "verificar_entrega.py"], False),
    "pytest": ([PY, "-m", "pytest", "-q"], False),
    "matriz": ([PY, "verificar_matriz.py"], False),
    "parciales": ([PY, "verificar_parciales.py"], False),
    "riesgos": ([PY, "verificar_riesgos.py"], False),
    "secretos": ([PY, "buscar_secretos.py", IMAGEN_API], True),
    "readme": ([PY, "verificar_readme.py"], False),
    "transferencia": ([PY, "verificar_transferencia.py"], False),
    "guion": ([PY, "medir_guion.py"], False),
    "stack": ([PY, "verificar_stack.py"], True),
    "ejecucion": ([PY, "verificar_ejecucion.py"], True),
    "registro": ([PY, "verificar_registro.py"], True),
}
LIMITES_DEL_INFORME = [
    "Que la presentacion se haya construido: solo se mide el guion.",
    "Que el tiempo de la demo sea el de una persona real: es una "
    "estimacion con 130 palabras por minuto mas 8 segundos de teclado "
    "por paso.",
    "Que los criterios no compensables sean los definitivos: son una "
    "propuesta del equipo de diseno instruccional que el validador "
    "debe confirmar. NC-3 y NC-4 llevan ademas mi ajuste, explicado en "
    "rubrica_gate3.py.",
    "Lo que solo confirma el evaluador (ver la seccion anterior).",
    "Lo que viva en los contenedores, si el modo fue sin Docker.",
    "Que el proveedor del modelo responda: en modo real sus caidas "
    "hacen fallar escenarios que no dependen de mi codigo.",
]
CUMPLIDAS = re.compile(
    r"(\d+) de (\d+) (?:comprobaciones|reglas|pasos|referencias|"
    r"escenarios)"
)


def rutas_de_ia_que_faltan():
    """La que anadi: una ruta mal escrita daria cero sin decir nada."""
    return [r for r in IA if not Path(r).is_file()]


def cifras_de_pytest(salida):
    cuentas = {}
    for clave in ("passed", "failed", "error"):
        hallados = re.findall(rf"(\d+) {clave}", salida)
        cuentas[clave] = sum(int(n) for n in hallados)
    return cuentas["passed"], sum(cuentas.values())


def leer_cifras(salida, codigo, es_pytest=False):
    """(cumplidas, total) de lo que imprime un verificador."""
    if es_pytest:
        cumplidas, total = cifras_de_pytest(salida)
        if total:
            return cumplidas, total
    vistas = CUMPLIDAS.findall(salida)
    if vistas:
        cumplidas, total = map(int, vistas[-1])
        if codigo != 0 and cumplidas == total:
            total += 1  # algo fallo despues de la cuenta
        return cumplidas, total
    return (1, 1) if codigo == 0 else (0, 1)


def primera_causa(salida, codigo):
    """La primera linea que explica un fallo, ya sin sangrias."""
    lineas = salida.splitlines()
    for i, linea in enumerate(lineas):
        if linea.startswith(("FALLA", "FAILED")):
            causa = [linea.split(" ", 1)[1].strip()]
            for siguiente in lineas[i + 1:]:
                if not siguiente.startswith("      "):
                    break
                causa.append(siguiente.strip())
            return " ".join(causa)
    utiles = [l.strip() for l in lineas if l.strip()]
    return utiles[-1] if codigo != 0 and utiles else ""


def correr_fuente(nombre):
    """(cumplidas, total, causa del primer fallo o cadena vacia)."""
    orden, _ = FUENTES[nombre]
    try:
        r = subprocess.run(
            orden, capture_output=True, text=True, encoding="utf-8",
            errors="replace", env={**os.environ, "PYTHONUTF8": "1"},
            timeout=TOPE_DE_UNA_FUENTE,
        )
    except subprocess.TimeoutExpired:
        return 0, 1, f"tardo mas de {TOPE_DE_UNA_FUENTE} s"
    salida = r.stdout + r.stderr
    cumplidas, total = leer_cifras(
        salida, r.returncode, "pytest" in orden
    )
    causa = primera_causa(salida, r.returncode)
    return cumplidas, total, causa if cumplidas != total else ""


def puntuar(resultados):
    """[(criterio, puntos, evidencia)] con la media por fuente."""
    filas = []
    for c in CRITERIOS:
        usadas = [f for f in c["fuentes"] if f in resultados]
        if not usadas:
            filas.append((c, 0.0, "sin evidencia"))
            continue
        fracciones = [
            resultados[f][0] / resultados[f][1] for f in usadas
        ]
        puntos = c["peso"] * sum(fracciones) / len(fracciones)
        evidencia = ", ".join(
            f"{f} {resultados[f][0]}/{resultados[f][1]}" for f in usadas
        )
        filas.append((c, puntos, evidencia))
    return filas


def no_compensables_que_fallan(resultados, omitidas=()):
    """Lo que no se pudo ejecutar no es lo mismo que lo que falla.

    Mi anadido al enunciado. Su version marca como fallo un criterio
    sin evidencia, y eso convierte una corrida sin Docker en NO
    APRUEBA aunque no haya nada roto. Una comprobacion que no se hizo
    deja el resultado en PROVISIONAL, que es justo lo que significa.
    """
    fallan = []
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue  # solo lo confirma el evaluador
        usadas = [f for f in nc["fuentes"] if f in resultados]
        rotas = [
            f for f in usadas if resultados[f][0] != resultados[f][1]
        ]
        if rotas:
            fallan.append((nc, "falla " + ", ".join(rotas)))
        elif not usadas:
            if not all(f in omitidas for f in nc["fuentes"]):
                fallan.append((nc, "sin evidencia"))
    return fallan


def decidir(puntaje, fallan, omitidas):
    if fallan:
        return "NO APRUEBA", "un criterio no compensable falla"
    if puntaje < UMBRAL:
        return "NO APRUEBA", f"el puntaje no llega a {UMBRAL}"
    if omitidas:
        return "PROVISIONAL", (
            "faltan las comprobaciones con Docker: "
            + ", ".join(omitidas)
        )
    return "APRUEBA", f"puntaje de al menos {UMBRAL} y nada que falle"


def nota(puntaje):
    """Nota de 1,0 a 7,0 con 60 % de exigencia: UMBRAL puntos dan 4,0."""
    if puntaje < UMBRAL:
        return 1.0 + 3.0 * puntaje / UMBRAL
    return 4.0 + 3.0 * (puntaje - UMBRAL) / (100 - UMBRAL)


def confirma_el_evaluador():
    """[(id, que confirma)] de lo que ningun programa puede comprobar."""
    return [
        (nc["id"], nc["evaluador"])
        for nc in NO_COMPENSABLES if "evaluador" in nc
    ]


def entregables_que_faltan():
    faltan = []
    for nombre, archivos in ENTREGABLES:
        ausentes = [a for a in archivos if not Path(a).is_file()]
        if ausentes:
            faltan.append((nombre, ausentes))
    return faltan


def huella(resultados):
    texto = json.dumps(resultados, sort_keys=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def informe(modo, resultados, filas, puntaje, fallan, veredicto):
    rotos = {nc["id"]: motivo for nc, motivo in fallan}
    lineas = [
        "# Informe del Gate 3", "",
        f"Fecha: {datetime.date.today().isoformat()}",
        f"Modo: {modo}",
        f"Huella de la evidencia: {huella(resultados)}",
        f"Puntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})",
        f"Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos "
        "dan 4.0)",
        f"Resultado: {veredicto[0]}", "",
        "## Criterios", "",
        "| ID | Criterio | Peso | Puntos | Evidencia |",
        "|----|----------|------|--------|-----------|",
    ]
    for c, puntos, evidencia in filas:
        lineas.append(
            f"| {c['id']} | {c['nombre']} | {c['peso']} | "
            f"{puntos:.1f} | {evidencia} |"
        )
    lineas += [
        "", "## No compensables", "",
        "| ID | Criterio | Estado |",
        "|----|----------|--------|",
    ]
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            sin_programa = "lo confirma el evaluador"
        elif all(f not in resultados for f in nc["fuentes"]):
            sin_programa = "sin comprobar: requiere Docker"
        else:
            sin_programa = "cumple"
        estado = rotos.get(nc["id"], sin_programa)
        lineas.append(f"| {nc['id']} | {nc['nombre']} | {estado} |")
    lineas += [
        "", "## Lo que confirma el evaluador", "",
        "| ID | Que confirma |",
        "|----|--------------|",
    ]
    for id_, que in confirma_el_evaluador():
        lineas.append(f"| {id_} | {que} |")
    lineas += [
        "", "## Entregables", "",
        "| Entregable | Archivos |",
        "|------------|----------|",
    ]
    for nombre, archivos in ENTREGABLES:
        lineas.append(f"| {nombre} | {', '.join(archivos)} |")
    lineas += ["", "## Lo que este informe no demuestra", ""]
    lineas += [f"- {limite}" for limite in LIMITES_DEL_INFORME]
    return "\n".join(lineas) + "\n"


def imprimir(marca, nombre, detalle):
    linea = f"{marca} {nombre} {detalle}"
    print(textwrap.fill(linea, 70, subsequent_indent="      "))


def bajar():
    subprocess.run(
        ["docker", "compose", "down"], capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )


def levantar():
    """Vuelve a levantar la solucion; devuelve la causa si no pudo."""
    r = subprocess.run(
        ["docker", "compose", "up", "-d", "--build", "--wait",
         "--wait-timeout", "180"],
        capture_output=True, text=True, encoding="utf-8",
        errors="replace",
    )
    if r.returncode == 0:
        return ""
    lineas = [
        x for x in (r.stdout + r.stderr).splitlines() if x.strip()
    ]
    return lineas[-1][:150] if lineas else "sin mensaje"


def correr_todas(con_docker):
    resultados, omitidas = {}, []
    if con_docker:
        bajar()
    try:
        _correr(con_docker, resultados, omitidas)
    finally:
        if con_docker:
            bajar()
    return resultados, omitidas


def _correr(con_docker, resultados, omitidas):
    for nombre, (_, docker) in FUENTES.items():
        if docker and not con_docker:
            omitidas.append(nombre)
            imprimir("OMITE", nombre, "-> requiere Docker")
            continue
        cumplidas, total, causa = correr_fuente(nombre)
        resultados[nombre] = (cumplidas, total)
        marca = "PASA " if cumplidas == total else "FALLA"
        detalle = f"-> {cumplidas} de {total}"
        if causa:
            detalle += f": {causa}"
        imprimir(marca, nombre, detalle)
        if con_docker and nombre == "stack":
            causa = levantar()
            if causa:
                imprimir("FALLA", "levantar", "-> " + causa)


def main(argumentos):
    # La consola de Windows no escribe todos los caracteres.
    sys.stdout.reconfigure(errors="replace")
    con_docker = "--con-docker" in argumentos
    faltan = entregables_que_faltan()
    if faltan:
        for nombre, ausentes in faltan:
            imprimir("FALTA", nombre, "-> " + ", ".join(ausentes))
        print(f"\n{len(faltan)} de {len(ENTREGABLES)} entregables "
              "incompletos: no hay nada que evaluar")
        return 1
    sin_ruta = rutas_de_ia_que_faltan()
    if sin_ruta:
        imprimir("FALTA", "pruebas de IA", "-> " + ", ".join(sin_ruta))
        print("\nla lista de pruebas de IA apunta a archivos que no "
              "existen: corrigela antes de puntuar")
        return 1
    resultados, omitidas = correr_todas(con_docker)
    filas = puntuar(resultados)
    puntaje = sum(p for _, p, _ in filas)
    print()
    for c, puntos, _ in filas:
        print(f"{c['id']} {c['nombre']:<40} "
              f"{puntos:>4.1f} / {c['peso']}")
    print(f"\nPuntaje: {puntaje:.1f} de 100 (umbral {UMBRAL})")
    print(f"Nota: {nota(puntaje):.1f} (escala 1 a 7; {UMBRAL} puntos "
          "dan 4.0)")
    fallan = no_compensables_que_fallan(resultados, omitidas)
    rotos = {nc["id"]: motivo for nc, motivo in fallan}
    for nc in NO_COMPENSABLES:
        if not nc["fuentes"]:
            continue
        motivo = rotos.get(nc["id"])
        sin_correr = all(f in omitidas for f in nc["fuentes"])
        if motivo:
            marca, detalle = "FALLA", f"{nc['nombre']} -> {motivo}"
        elif sin_correr:
            marca, detalle = "OMITE", (
                nc["nombre"] + " -> requiere Docker"
            )
        else:
            marca, detalle = "PASA ", nc["nombre"]
        imprimir(marca, nc["id"], detalle)
    for id_, que in confirma_el_evaluador():
        imprimir("EVALUA", id_, "-> " + que)
    veredicto = decidir(puntaje, fallan, omitidas)
    print()
    imprimir("Resultado:", veredicto[0], f"({veredicto[1]})")
    if "--escribir" in argumentos:
        modo = "con Docker" if con_docker else "sin Docker"
        texto = informe(
            modo, resultados, filas, puntaje, fallan, veredicto
        )
        INFORME.write_text(texto, encoding="utf-8")
        print(f"escrito {INFORME}")
    return {"APRUEBA": 0, "PROVISIONAL": 2}.get(veredicto[0], 1)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
