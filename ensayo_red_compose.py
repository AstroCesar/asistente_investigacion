"""Prueba los dos fallos de red de la lección y deja Compose apagado."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import httpx2

from verificar_stack import INTERFAZ, compose


PREGUNTA = "¿Cada cuánto se planifican las tomas?"


def preguntar() -> httpx2.Response:
    return httpx2.get(INTERFAZ + "/preguntar", params={"texto": PREGUNTA}, timeout=10)


def ejecutar() -> bool:
    cumplidas = 0
    try:
        with TemporaryDirectory(prefix="b38_red_") as carpeta:
            variante = Path(carpeta) / "localhost.yaml"
            variante.write_text(
                "services:\n  interfaz:\n    environment:\n      API_URL: http://localhost:8000\n",
                encoding="utf-8",
            )
            codigo, _ = compose("up", "-d", "--build", "--wait", "--wait-timeout", "120",
                                archivos_extra=(variante,))
            if codigo:
                print("FALLA RED-1: no arrancó la variante con localhost")
                return False
            respuesta = preguntar()
            codigo_local, salud_local = compose(
                "exec", "-T", "interfaz", "python", "-c",
                "import urllib.request; print(urllib.request.urlopen('http://localhost:8000/salud').read().decode())",
                archivos_extra=(variante,),
            )
            datos_locales = json.loads(salud_local) if codigo_local == 0 else {}
            propia_interfaz = (datos_locales.get("estado") == "ok"
                               and datos_locales.get("api") == "http://localhost:8000")
            ok = respuesta.status_code == 404 and propia_interfaz
            print(f"{'PASA ' if ok else 'FALLA'} RED-1 localhost llamó a la propia interfaz -> "
                  f"{respuesta.status_code}; salud local: {propia_interfaz}")
            cumplidas += int(ok)

            codigo, _ = compose("up", "-d", "--force-recreate", "--wait", "--wait-timeout", "120")
            if codigo:
                print("FALLA RED-2: no se pudo restaurar la dirección de la API")
                return False
            salud = httpx2.get(INTERFAZ + "/salud", timeout=5).json()
            restaurada = salud.get("api") == "http://api:8000"
            codigo, _ = compose("stop", "api")
            if codigo:
                print("FALLA RED-2: no se pudo detener la API")
                return False
            respuesta = preguntar()
            ok = (restaurada and respuesta.status_code == 502
                  and respuesta.json().get("codigo") == "api_no_disponible")
            print(f"{'PASA ' if ok else 'FALLA'} RED-2 API detenida -> {respuesta.status_code}; código correcto: {ok}")
            cumplidas += int(ok)
            compose("start", "api")
    except Exception as error:
        print(f"FALLA ensayo de red -> {type(error).__name__}")
        return False
    finally:
        compose("down")
    print(f"\n{cumplidas} de 2 ensayos de red cumplidos; composición apagada")
    return cumplidas == 2


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
