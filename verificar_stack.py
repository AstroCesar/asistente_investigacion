"""Levanta los dos servicios, comprueba su conexión y los apaga al terminar."""

import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import httpx2

from casos import CASOS, ejecutar_caso


RAIZ = Path(__file__).resolve().parent
PROYECTO = "investigacion-b38-" + uuid4().hex[:8]
API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
PREGUNTA = "¿Cada cuánto se planifican las tomas?"


def compose(*argumentos: str, archivos_extra: tuple[Path, ...] = ()) -> tuple[int, str]:
    # La prueba usa la plantilla vacía. Una clave del equipo no pasa al contenedor.
    entorno = os.environ.copy()
    entorno["API_KEY"] = ""
    entorno["MODELO"] = "simulado"
    entorno["PERMITIR_RESPALDO"] = "0"
    entorno["ENTORNO"] = "desarrollo"
    for nombre in ("COMPOSE_FILE", "COMPOSE_PROJECT_NAME", "COMPOSE_ENV_FILES"):
        entorno.pop(nombre, None)
    try:
        comando = ["docker", "compose", "-p", PROYECTO, "-f", "compose.yaml"]
        for archivo in archivos_extra:
            comando.extend(("-f", str(archivo)))
        comando.extend(("--env-file", ".env.example", *argumentos))
        resultado = subprocess.run(
            comando,
            cwd=RAIZ, env=entorno, capture_output=True, text=True,
            encoding="utf-8", errors="replace",
            timeout=600, check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        return 1, type(error).__name__
    return resultado.returncode, (resultado.stdout + resultado.stderr).strip()


def configuracion_valida() -> tuple[bool, str]:
    codigo, salida = compose("config", "--quiet")
    return codigo == 0 and not salida, (
        "compose.yaml válido; config --quiet no mostró valores" if codigo == 0 and not salida
        else "Compose rechazó la configuración"
    )


def arranca() -> tuple[bool, str]:
    codigo, _ = compose("up", "-d", "--build", "--wait", "--wait-timeout", "120")
    return codigo == 0, (
        "docker compose up terminó con los dos servicios listos" if codigo == 0
        else "No arrancó el stack; revisa Docker y los puertos 8000 y 8080"
    )


def servicios_sanos() -> tuple[bool, str]:
    codigo, texto = compose("ps", "--format", "json")
    if codigo:
        return False, "No se pudo consultar el estado de Compose"
    try:
        if texto.lstrip().startswith("["):
            filas = json.loads(texto)
        else:
            filas = [json.loads(linea) for linea in texto.splitlines() if linea.strip()]
    except json.JSONDecodeError:
        return False, "Compose devolvió un estado que no se pudo leer"
    estados = {fila["Service"]: fila.get("Health") or fila.get("State") for fila in filas}
    return set(estados) == {"api", "interfaz"} and set(estados.values()) == {"healthy"}, (
        f"servicios: {estados}"
    )


def api_responde() -> tuple[bool, str]:
    respuesta = httpx2.get(API + "/salud", timeout=5)
    datos = respuesta.json()
    correcto = (respuesta.status_code == 200 and datos.get("estado") == "ok"
                and datos.get("modelo") == "sin clave")
    return correcto, f"GET /salud -> {respuesta.status_code}; modelo: {datos.get('modelo')}"


def interfaz_llega_a_api() -> tuple[bool, str]:
    archivo = RAIZ / "docs" / "datos_prueba" / "plan_transito.txt"
    with archivo.open("rb") as contenido:
        carga = httpx2.post(
            API + "/documentos",
            files={"archivo": (archivo.name, contenido, "text/plain")}, timeout=10,
        )
    if carga.status_code != 201:
        return False, f"carga de {archivo.name} -> {carga.status_code}"
    respuesta = httpx2.get(
        INTERFAZ + "/preguntar", params={"texto": PREGUNTA}, timeout=10,
    )
    datos = respuesta.json()
    invalida = httpx2.get(
        INTERFAZ + "/preguntar", params={"texto": "a"}, timeout=10,
    )
    correcto = (respuesta.status_code == 200
                and "cada 10 minutos" in datos.get("respuesta", "")
                and datos.get("fuentes") == [archivo.name]
                and invalida.status_code == 422
                and invalida.json().get("codigo") == "entrada_invalida")
    return correcto, (
        f"carga 201; consulta {respuesta.status_code}; "
        f"fuentes: {datos.get('fuentes')}; inválida {invalida.status_code}"
    )


def casos_pasan() -> tuple[bool, str]:
    fallos = []
    with httpx2.Client(base_url=API, timeout=10) as cliente:
        for caso in CASOS:
            ok, _, _ = ejecutar_caso(cliente, caso)
            if not ok:
                fallos.append(caso["id"])
    bien = len(CASOS) - len(fallos)
    detalle = f"{bien} de {len(CASOS)} casos en la API"
    if fallos:
        detalle += f"; fallaron: {', '.join(fallos)}"
    return not fallos, detalle


def baja_limpia() -> tuple[bool, str]:
    codigo, _ = compose("down")
    codigo_ps, restantes = compose("ps", "-q")
    correcto = codigo == 0 and codigo_ps == 0 and not restantes
    return correcto, "no quedan contenedores del proyecto" if correcto else "quedaron contenedores del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml válido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "ambos servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la interfaz obtiene una respuesta citada", interfaz_llega_a_api),
    ("STK-6", "la tabla de casos pasa", casos_pasan),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar() -> bool:
    cumplidas = 0
    try:
        for indice, (identificador, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {type(error).__name__}"
            print(f"{'PASA ' if ok else 'FALLA'} {identificador} {descripcion} -> {evidencia}")
            cumplidas += int(ok)
            if indice < 2 and not ok:
                break
    finally:
        compose("down")
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
