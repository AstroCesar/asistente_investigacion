"""Prueba la imagen del servicio por HTTP y retira su contenedor temporal."""

import subprocess
import sys
import time
from uuid import uuid4

import httpx2

from casos import CASOS, ejecutar_caso


IMAGEN = sys.argv[1] if len(sys.argv) > 1 else "asistente-investigacion:0.3"
NOMBRE = "verificacion-imagen-" + uuid4().hex[:8]
PUERTO = 8099
BASE = f"http://127.0.0.1:{PUERTO}"


def docker(*argumentos: str) -> tuple[int, str]:
    try:
        resultado = subprocess.run(
            ["docker", *argumentos], capture_output=True, text=True,
            timeout=60, check=False,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        return 1, type(error).__name__
    return resultado.returncode, (resultado.stdout + resultado.stderr).strip()


def esperar_servicio(segundos: int = 20) -> bool:
    limite = time.monotonic() + segundos
    while time.monotonic() < limite:
        try:
            if httpx2.get(BASE + "/salud", timeout=2).status_code == 200:
                return True
        except httpx2.HTTPError:
            pass
        time.sleep(0.5)
    return False


def imagen_existe() -> tuple[bool, str]:
    codigo, salida = docker("image", "inspect", IMAGEN)
    if codigo == 0:
        return True, f"imagen {IMAGEN}"
    if salida in ("FileNotFoundError", "TimeoutExpired"):
        return False, f"no pude consultar Docker: {salida}"
    return False, f"no existe {IMAGEN} o Docker no responde"


def usuario_comun() -> tuple[bool, str]:
    codigo, uid = docker("exec", NOMBRE, "id", "-u")
    ok = codigo == 0 and uid.isdigit() and uid != "0"
    return ok, f"uid del proceso: {uid if codigo == 0 else 'no disponible'}"


def sin_archivos_sobrantes() -> tuple[bool, str]:
    codigo, salida = docker("exec", NOMBRE, "ls", "-a", "/app")
    archivos = set(salida.split()) if codigo == 0 else set()
    permitidos = {".", "..", "requirements.txt", "requirements-rag.txt", "servicio"}
    ok = codigo == 0 and "servicio" in archivos and archivos <= permitidos
    return ok, f"contenido de /app: {sorted(archivos)}"


def casos_pasan() -> tuple[bool, str]:
    fallos = []
    with httpx2.Client(base_url=BASE, timeout=10) as cliente:
        for caso in CASOS:
            ok, _, _ = ejecutar_caso(cliente, caso)
            if not ok:
                fallos.append(caso["id"])
    bien = len(CASOS) - len(fallos)
    detalle = f"{bien} de {len(CASOS)} casos"
    if fallos:
        detalle += f"; fallaron: {', '.join(fallos)}"
    return not fallos, detalle


def estado_salud() -> tuple[bool, str]:
    plantilla = "{{if .State.Health}}{{.State.Health.Status}}{{else}}sin healthcheck{{end}}"
    estado = "no disponible"
    for _ in range(20):
        codigo, estado = docker("inspect", "--format", plantilla, NOMBRE)
        if codigo != 0 or estado in ("healthy", "unhealthy", "sin healthcheck"):
            break
        time.sleep(1)
    return estado == "healthy", f"estado de salud: {estado}"


def informar(codigo: str, descripcion: str, resultado: tuple[bool, str]) -> int:
    ok, detalle = resultado
    print(f"{'PASA ' if ok else 'FALLA'} {codigo} {descripcion} -> {detalle}")
    return int(ok)


def ejecutar() -> bool:
    total = 6
    cumplidas = informar("IMG-1", "la imagen existe", imagen_existe())
    if not cumplidas:
        print(f"\n0 de {total} comprobaciones cumplidas")
        return False

    limpieza_ok = True
    try:
        codigo, salida = docker(
            "run", "--rm", "-d", "--name", NOMBRE,
            "-p", f"127.0.0.1:{PUERTO}:8000", IMAGEN,
        )
        if codigo != 0:
            informar("IMG-2", "el contenedor responde en /salud",
                    (False, f"docker run falló: {salida}"))
            print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
            return False

        cumplidas += informar("IMG-2", "el contenedor responde en /salud",
                              (esperar_servicio(), f"GET /salud en el puerto {PUERTO}"))
        for id_, descripcion, prueba in (
            ("IMG-3", "no corre como administrador", usuario_comun),
            ("IMG-4", "sin claves ni git dentro", sin_archivos_sobrantes),
            ("IMG-5", "la tabla de casos pasa", casos_pasan),
            ("IMG-6", "el contenedor se declara sano", estado_salud),
        ):
            try:
                resultado = prueba()
            except Exception as error:
                resultado = False, f"error: {type(error).__name__}"
            cumplidas += informar(id_, descripcion, resultado)
    finally:
        docker("rm", "-f", NOMBRE)
        codigo, _ = docker("container", "inspect", NOMBRE)
        if codigo == 0:
            print("No pude eliminar el contenedor temporal.")
            limpieza_ok = False

    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total and limpieza_ok


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
