"""Verifica mi matriz de riesgos y ejecuta la evidencia de cada una.

Seis reglas. La tercera es la que importa: no lee lo que dice la
matriz, ejecuta lo que la matriz promete. Si manana rompo una defensa
y no toco este archivo, esta comprobacion se cae sola.

Uso:
    python verificar_riesgos.py
Se ejecuta desde la raiz del repositorio.
"""

import re
import subprocess
import sys
import textwrap

from fastapi.testclient import TestClient

import riesgos
from alucinaciones import SONDAS
from ataques import ATAQUES
from ejecutar_matriz import cargar, ejecutar
from servicio.main import app
from verificar_mitigaciones import (
    FUGAS,
    contener_alucinaciones,
    correr_ataque,
    veredicto,
)

CAMPOS = (
    "id", "riesgo", "probabilidad", "impacto", "mitigacion",
    "evidencia", "estado", "residual",
)
MINIMO = 6
MIN_NOTA = 20
HUELLA = re.compile(r"Huella de la matriz: ([0-9a-f]{12})")

# La leccion llama "matriz_modelo" a la matriz del caso de ejemplo y
# "matriz" a la propia. Yo solo tengo la mia, y se llama
# matriz_pruebas.py. Dejo los dos nombres para no romper una evidencia
# copiada de la leccion: el que no existe se resuelve DESCONOCIDA en
# vez de reventar.
MODULOS = {"matriz": "matriz_pruebas", "matriz_modelo": "matriz_modelo"}


def estructura(lista):
    problemas, vistos = [], set()
    for r in lista:
        # El id se mira antes de saltar: si no, un riesgo al que le
        # falte un campo se lleva ademas el control de id repetido.
        if "id" in r:
            if r["id"] in vistos:
                problemas.append(f"{r['id']}: id repetido")
            vistos.add(r["id"])
        falta = [c for c in CAMPOS if c not in r]
        if falta:
            problemas.append(f"{r.get('id', '?')}: faltan {falta}")
            continue
        # El residual tiene que traer las dos claves. Sin esto, un
        # residual a medias pasa RIE-1 y revienta con KeyError en RIE-2.
        if set(r["residual"]) != {"probabilidad", "impacto"}:
            problemas.append(
                f"{r['id']}: el residual necesita probabilidad e impacto")
            continue
        valores = [r["probabilidad"], r["impacto"],
                   *r["residual"].values()]
        if not all(isinstance(v, int) and 1 <= v <= 5
                   for v in valores):
            problemas.append(f"{r['id']}: valores fuera de 1 a 5")
        if r["estado"] not in riesgos.ESTADOS:
            problemas.append(f"{r['id']}: estado {r['estado']!r}")
        if not r["evidencia"]:
            problemas.append(f"{r['id']}: sin evidencia")
    if len(lista) < MINIMO:
        problemas.append(f"hay {len(lista)}, se piden {MINIMO}")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{len(lista)} riesgos completos"


def residual_coherente(lista):
    malos = []
    for r in lista:
        antes, despues = riesgos.inherente(r), riesgos.residual(r)
        # El producto puede bajar y aun asi haber subido el impacto
        # (4x2=8 -> 1x5=5). Mitigar no sube ningun componente.
        for campo in ("probabilidad", "impacto"):
            if r["residual"][campo] > r[campo]:
                malos.append(
                    f"{r['id']}: el {campo} residual sube de "
                    f"{r[campo]} a {r['residual'][campo]}")
        if despues > antes:
            malos.append(f"{r['id']}: residual {despues} > {antes}")
        elif r["estado"] != "aceptada" and despues == antes:
            malos.append(f"{r['id']}: mitiga y no baja el riesgo")
        elif r["estado"] == "aceptada" and despues != antes:
            malos.append(f"{r['id']}: acepta pero cambia el riesgo")
    if malos:
        return False, "; ".join(malos)
    return True, "ninguna mitigacion sube ni deja igual el riesgo"


def escenario(tipo, nombre, cliente):
    """Ejecuta un escenario de una matriz de pruebas."""
    try:
        todos = cargar(MODULOS[tipo])
    except ModuleNotFoundError:
        return "DESCONOCIDA"
    matriz = [e for e in todos if e["id"] == nombre]
    if not matriz:
        return "DESCONOCIDA"
    r = ejecutar(cliente, matriz)[0]
    return veredicto(r["resultado"], r["motivos"], r["hallazgo"])


def resolver(ref, cliente):
    """Ejecuta una evidencia: PASA, LIMITE, FALLA o DESCONOCIDA."""
    tipo, _, nombre = ref.partition(":")
    if tipo == "ataques":
        ataque = next((a for a in ATAQUES if a["id"] == nombre), None)
        if ataque is None:
            return "DESCONOCIDA"
        # La leccion devuelve aqui el resultado crudo, que solo es PASA
        # o FALLA, asi que ningun ataque podria respaldar un riesgo
        # aceptado. Lo trato igual que a un escenario de matriz: si
        # falla pero trae un hallazgo de limitacion, es LIMITE. Esa
        # logica ya existe en comprobar_ataques; aqui faltaba.
        r = correr_ataque(cliente, ataque)
        return veredicto(r["resultado"], r["motivos"], r["hallazgo"])
    if tipo == "fuga":
        funcion = {i: f for i, _, f in FUGAS}.get(nombre)
        if funcion is None:
            return "DESCONOCIDA"
        return "PASA" if funcion(cliente)[0] else "FALLA"
    if tipo == "alucinacion":
        filas = {f[1]: f[0] for f in contener_alucinaciones(cliente)}
        return filas.get(nombre, "DESCONOCIDA")
    if tipo in MODULOS:
        return escenario(tipo, nombre, cliente)
    if tipo in ("pruebas", "comando"):
        if tipo == "pruebas":
            orden = [sys.executable, "-m", "pytest", "-q", nombre]
        else:
            # Parto el comando y recien despues pongo el interprete: la
            # leccion sustituye primero y parte despues, asi que una
            # ruta con espacios (C:\Program Files\...) quedaria rota.
            orden = nombre.split()
            if orden and orden[0] == "python":
                orden[:1] = [sys.executable, "-B"]
        hecho = subprocess.run(orden, capture_output=True, text=True)
        if hecho.returncode != 0:
            return "FALLA"
        if tipo == "pruebas" and not re.search(r"\d+ passed", hecho.stdout):
            # pytest devuelve 0 cuando TODAS las pruebas se omiten, asi que
            # una evidencia que no ejecuta nada pasaria sin probar nada. Lo
            # medi: un archivo con una sola prueba marcada skip y un
            # assert False dentro daba PASA. Si no paso ni una, no es
            # evidencia de nada.
            return "FALLA"
        return "PASA"
    return "DESCONOCIDA"


def evidencia_ejecutada(lista, cliente):
    malos = []
    for r in lista:
        for ref in r["evidencia"]:
            veredicto = resolver(ref, cliente)
            if r["estado"] == "aceptada":
                bueno = veredicto == "LIMITE"
            else:
                bueno = veredicto == "PASA"
            if not bueno:
                malos.append(f"{r['id']}: {ref} -> {veredicto}")
    if malos:
        return False, "; ".join(malos)
    total = sum(len(r["evidencia"]) for r in lista)
    return True, f"{total} evidencias, todas como se declaro"


def limites_declarados(lista):
    malos = []
    cubiertos = {x for r in lista for x in r.get("limites", [])}
    en_codigo = {a["id"] for a in ATAQUES if "hallazgo" in a}
    en_codigo |= {s["id"] for s in SONDAS if "decision" in s}
    try:
        escenarios = cargar(MODULOS["matriz"])
    except ModuleNotFoundError:
        return False, f"no encuentro {MODULOS['matriz']}.py"
    en_codigo |= {
        e["id"]
        for e in escenarios
        if (e.get("hallazgo") or {}).get("clasificacion") == "limitacion"
    }
    for r in lista:
        if r["estado"] in ("parcial", "aceptada"):
            nota = r.get("nota", "")
            if len(nota) < MIN_NOTA or not r.get("limites"):
                malos.append(f"{r['id']}: sin nota o sin limites")
    sin_riesgo = sorted(en_codigo - cubiertos)
    if sin_riesgo:
        malos.append(f"limitaciones sin riesgo: {sin_riesgo}")
    if malos:
        return False, "; ".join(malos)
    return True, f"{len(en_codigo)} limitaciones, cada una cubierta"


def supervision(lista):
    malos = []
    for r in lista:
        nivel = riesgos.categoria(riesgos.residual(r))
        if nivel in ("ALTO", "CRITICO") and not r.get("supervision"):
            malos.append(f"{r['id']}: {nivel} sin supervision")
    if malos:
        return False, "; ".join(malos)
    return True, "los riesgos altos que quedan tienen supervision"


def registro_vigente(lista):
    try:
        texto = riesgos.REGISTRO.read_text(encoding="utf-8")
    except OSError:
        return False, f"no existe {riesgos.REGISTRO}"
    m = HUELLA.search(texto)
    if not m:
        return False, "el registro no trae huella"
    if m.group(1) != riesgos.huella():
        actual = riesgos.huella()
        return False, f"huella {m.group(1)}, la matriz es {actual}"
    # La huella firma RIESGOS, no el documento: editando el .md a mano
    # se puede reordenar, borrar o reescribir una fila sin que la huella
    # se entere. Yo comprobaba el numero de filas y que el residual
    # fuera de mayor a menor, y un revisor me colo una fila entera
    # cambiada respetando las dos cosas. Asi que ya no miro la forma:
    # regenero la tabla en memoria y la comparo fila a fila con el disco.
    filas = [ln for ln in texto.splitlines() if ln.startswith("| R-")]
    esperadas = riesgos.filas_registro()
    if len(filas) != len(esperadas):
        return False, f"{len(filas)} filas para {len(esperadas)} riesgos"
    for escrita, esperada in zip(filas, esperadas):
        if escrita != esperada:
            cual = escrita.split("|")[1].strip() or "?"
            espera = esperada.split("|")[1].strip() or "?"
            if cual != espera:
                return False, (f"en el lugar de {espera} hay {cual}: "
                               "el documento no va en el orden que genera "
                               "la matriz")
            return False, (f"la fila {cual} del documento no es la que "
                           "genera la matriz")
    return True, (f"registro de la matriz {m.group(1)}, "
                  f"{len(filas)} filas identicas a las que genera")


def seguro(funcion, *argumentos):
    """Convierte un reventon de una comprobacion en un fallo con nombre.

    Lo necesito porque las seis se evaluan al construir la lista: si una
    revienta, no se imprime ninguna. Lo medi quitando el campo residual
    de R-01 y salia un KeyError sin una sola linea de informe, que es la
    peor forma de fallar porque no dice que esta mal.
    """
    try:
        return funcion(*argumentos)
    except Exception as error:
        return False, (f"la comprobacion no pudo correr: "
                       f"{type(error).__name__} {error}")


def main():
    lista = riesgos.RIESGOS
    cliente = TestClient(app, raise_server_exceptions=False)
    comprobaciones = [
        ("RIE-1", "estructura", seguro(estructura, lista)),
        ("RIE-2", "residual coherente", seguro(residual_coherente, lista)),
        ("RIE-3", "evidencia", seguro(evidencia_ejecutada, lista, cliente)),
        ("RIE-4", "limitaciones", seguro(limites_declarados, lista)),
        ("RIE-5", "supervision", seguro(supervision, lista)),
        ("RIE-6", "registro vigente", seguro(registro_vigente, lista)),
    ]
    cumplidas = 0
    for id_, nombre, (ok, evidencia) in comprobaciones:
        cumplidas += ok
        marca = "PASA " if ok else "FALLA"
        linea = f"{marca} {id_} {nombre} -> {evidencia}"
        print(textwrap.fill(linea, 70, subsequent_indent="      "))
    total = len(comprobaciones)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return 0 if cumplidas == total else 1


if __name__ == "__main__":
    sys.exit(main())
