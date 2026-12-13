"""Comprueba los archivos y las evidencias del cierre de la Unidad 3.3."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
REVISION = RAIZ / "docs" / "verificacion_cruzada.md"
# Las secciones que el bloque 44 pide, con los nombres que uso yo. La
# descripcion inicial no esta aqui porque no es un titulo: son las lineas
# de arriba del todo, y eso lo juzga una persona, no un script.
SECCIONES = (
    "Requisitos",
    "Instalación para desarrollo",
    "Configuración",
    "Cómo arrancar",
    "Cómo comprobar que funciona",
    "Pruebas",
    "Ensayos de modelos y decisiones",
    "Alcance pendiente",
    "Estructura del repositorio",
    "Limitaciones conocidas",
    "Cómo detener",
    "Problemas frecuentes",
)
ARCHIVOS_ENTREGA = (
    "compose.yaml", "Dockerfile", "interfaz/Dockerfile", ".dockerignore",
    "interfaz/.dockerignore", ".env.example", ".gitignore",
    "verificar_stack.py", "buscar_secretos.py", "verificar_entrega.py",
    "docs/verificacion_cruzada.md",
)
# El README también menciona este estado local del Gate 2. Se crea al aprobar
# un prompt y .gitignore lo excluye; un clon nuevo no debe traerlo.
ARCHIVOS_GENERADOS = {"prompt_activo.json"}

# Archivos del proyecto de ejemplo del curso. Los nombro en el README
# precisamente para decir que NO estan en mi arquitectura y donde esta
# en su lugar cada cosa. Sin esta lista, ENT-4 los leia como archivos
# mios que faltaban y marcaba un fallo por explicar bien una diferencia.
# servicio/cadena.py salio de aqui: ya existe, es la puerta por la que
# pasan mis dos salidas.
ARCHIVOS_DEL_EJEMPLO = {"contratos.py", "diagnostico.py"}


def leer(ruta: str) -> str | None:
    archivo = RAIZ / ruta
    return archivo.read_text(encoding="utf-8") if archivo.is_file() else None


def secciones_readme() -> dict[str, str]:
    texto = leer("README.md") or ""
    partes = re.split(r"^## (.+?)\s*$", texto, flags=re.MULTILINE)
    return {partes[i]: partes[i + 1] for i in range(1, len(partes) - 1, 2)}


def leer_composicion() -> dict | None:
    entorno = os.environ.copy()
    entorno["API_KEY"] = ""
    for nombre in ("COMPOSE_FILE", "COMPOSE_PROJECT_NAME", "COMPOSE_ENV_FILES"):
        entorno.pop(nombre, None)
    try:
        resultado = subprocess.run(
            ["docker", "compose", "--env-file", ".env.example", "config", "--format", "json"],
            cwd=RAIZ, env=entorno, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=30, check=False,
        )
        if resultado.returncode:
            return None
        return json.loads(resultado.stdout)
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return None


def composicion() -> tuple[bool, str]:
    datos = leer_composicion()
    if datos is None:
        return False, "Docker Compose no pudo leer compose.yaml"
    servicios = datos.get("services", {})
    if len(servicios) < 2:
        return False, f"hay {len(servicios)} servicio(s); se piden al menos dos"
    sin_version = [nombre for nombre, datos in servicios.items()
                   if not datos.get("image") or datos["image"].endswith(":latest")]
    if sin_version:
        return False, f"imagen sin versión fija: {sin_version}"
    if not any(datos.get("depends_on") for datos in servicios.values()):
        return False, "ningún servicio declara depends_on"
    return True, f"servicios {sorted(servicios)} con imágenes versionadas y depends_on"


def readme_con_secciones() -> tuple[bool, str]:
    if leer("README.md") is None:
        return False, "falta README.md"
    faltan = [titulo for titulo in SECCIONES if titulo not in secciones_readme()]
    return not faltan, (f"están las {len(SECCIONES)} secciones" if not faltan
                        else f"faltan secciones: {faltan}")


def variables_del_servicio() -> list[str]:
    """Nombres de entorno que lee el codigo de servicio/.

    Los saco del codigo y no de .env.example ni de compose.yaml porque el
    codigo es la fuente de verdad: una variable puede tener valor por
    omision y no aparecer en ninguno de los dos. Me paso justo eso con
    EMBEDDING_MODEL, que servicio/rag.py:420 lee con
    gemini-embedding-001 por omision y no estaba documentada en ningun
    sitio. Cambiarla obliga a preparar el indice de nuevo, asi que no es
    un detalle.
    """
    nombres = set()
    for archivo in sorted((RAIZ / "servicio").glob("*.py")):
        texto = archivo.read_text(encoding="utf-8")
        nombres.update(re.findall(
            r"(?:getenv\(\s*|environ\.get\(\s*|environ\[\s*)[\"\']([A-Z][A-Z0-9_]*)[\"\']",
            texto))
    return sorted(nombres)


def variables_documentadas() -> tuple[bool, str]:
    """Comprueba las dos direcciones: el ejemplo y el codigo.

    Antes solo miraba .env.example contra el README, que es comparar una
    copia con otra copia: lo que no estuviera en el ejemplo tampoco se
    echaba de menos en el README.
    """
    ejemplo = leer(".env.example")
    secciones = secciones_readme()
    if ejemplo is None or "Configuración" not in secciones:
        return False, "falta .env.example o la sección Configuración"
    del_ejemplo = re.findall(r"^([A-Z][A-Z0-9_]*)=", ejemplo, re.MULTILINE)
    del_codigo = variables_del_servicio()
    explicadas = secciones["Configuración"]
    sin_explicar = [nombre for nombre in sorted(set(del_ejemplo) | set(del_codigo))
                    if not re.search(rf"\b{re.escape(nombre)}\b", explicadas)]
    return not sin_explicar, (
        f"explica {len(del_ejemplo)} de .env.example y {len(del_codigo)} que lee servicio/"
        if not sin_explicar else f"variables sin explicar: {sin_explicar}")


def archivos_existentes() -> tuple[bool, str]:
    texto = leer("README.md")
    if texto is None:
        return False, "falta README.md"
    enlaces = re.findall(r"!?(?:\[[^\]]*\])\(([^)]+)\)", texto)
    locales = [enlace.split("#", 1)[0] for enlace in enlaces
               if not enlace.startswith(("https://", "http://", "#"))]
    en_codigo = re.findall(r"(?<!`)`([^`\n]+)`(?!`)", texto)
    patron_archivo = r"[\w./-]+\.(?:py|md|txt|yaml|yml|json|jsonl|svg|png|toml)"
    omitidos = ARCHIVOS_GENERADOS | ARCHIVOS_DEL_EJEMPLO
    citados = [nombre for nombre in en_codigo
               if re.fullmatch(patron_archivo, nombre) and nombre not in omitidos]
    rutas = sorted(set(ARCHIVOS_ENTREGA) | set(locales) | set(citados))
    def existe(ruta: str) -> bool:
        if (RAIZ / ruta).is_file():
            return True
        # El README puede llamar a un dato por su nombre, sin repetir su carpeta.
        return "/" not in ruta and (RAIZ / "docs" / "datos_prueba" / ruta).is_file()
    faltan = [ruta for ruta in rutas if not existe(ruta)]
    return not faltan, (f"existen {len(rutas)} archivos de la entrega y citados"
                        if not faltan else f"archivos que faltan: {faltan}")


def puertos_documentados() -> tuple[bool, str]:
    secciones = secciones_readme()
    if "Cómo arrancar" not in secciones:
        return False, "falta la sección Cómo arrancar"
    composicion = leer_composicion()
    if composicion is None:
        return False, "no se pudieron leer los puertos de Compose"
    servicios = composicion.get("services", {})
    puertos = sorted({str(puerto["published"]) for datos in servicios.values()
                      for puerto in datos.get("ports", [])})
    explicados = secciones["Cómo arrancar"]
    faltan = [puerto for puerto in puertos
              if not re.search(rf"https?://[^\s`]+:{re.escape(puerto)}(?:\b|/)", explicados)]
    return not faltan, (f"direcciones publicadas con puertos {puertos}"
                        if not faltan else f"puertos sin dirección documentada: {faltan}")


def revision_valida() -> tuple[bool, str]:
    texto = leer("docs/verificacion_cruzada.md")
    if texto is None:
        return False, "falta docs/verificacion_cruzada.md"
    errores = []
    for campo in ("Revisor", "Repositorio revisado", "Fecha"):
        valor = re.search(rf"^{campo}:\s*(.+)$", texto, re.MULTILINE)
        if not valor or valor.group(1).strip().lower() == "pendiente":
            errores.append(f"{campo} pendiente")
    if "Se siguió únicamente: README.md" not in texto:
        errores.append("falta confirmar que se siguió solo el README")
    estados = {}
    for numero in range(1, 7):
        codigo = f"VC-{numero}"
        coincidencia = re.search(rf"^- {codigo} \([^)]+\): (PASA|FALLA) - (.+)$", texto, re.MULTILINE)
        if not coincidencia or not coincidencia.group(2).strip():
            errores.append(f"{codigo} sin PASA/FALLA y evidencia")
        else:
            estados[codigo] = coincidencia.group(1)
    hallazgos = re.findall(
        r"^- Hallazgo \d+ \((VC-[1-6])\): .+\n  Decisión: (aceptado|rechazado|aplazado) - .+$",
        texto, re.MULTILINE,
    )
    lineas_hallazgo = re.findall(r"^- Hallazgo \d+ ", texto, re.MULTILINE)
    if len(hallazgos) != len(lineas_hallazgo):
        errores.append("hay hallazgos sin decisión válida y motivo")
    if not hallazgos and not re.search(r"^Sin hallazgos\s*$", texto, re.MULTILINE):
        errores.append("falta registrar hallazgos o escribir Sin hallazgos")
    citados = {codigo for codigo, _ in hallazgos}
    for codigo, estado in estados.items():
        if estado == "FALLA" and codigo not in citados:
            errores.append(f"{codigo} falla sin hallazgo asociado")
    return not errores, (f"seis criterios y {len(hallazgos)} hallazgo(s)" if not errores
                         else "; ".join(errores))


def sin_secretos() -> tuple[bool, str]:
    datos = leer_composicion()
    if datos is None:
        return False, "no se pudieron leer las imágenes de Compose"
    imagenes = sorted({servicio.get("image", "") for servicio in datos.get("services", {}).values()})
    fallos = []
    for imagen in imagenes:
        try:
            resultado = subprocess.run(
                [sys.executable, "buscar_secretos.py", imagen], cwd=RAIZ,
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                timeout=60, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            fallos.append(imagen)
            continue
        if resultado.returncode or "5 de 5 comprobaciones cumplidas" not in resultado.stdout:
            fallos.append(imagen)
    return not fallos, (f"{len(imagenes)} imágenes: 5 de 5 cada una" if not fallos
                        else f"revisión de secretos pendiente o fallida: {fallos}")


COMPROBACIONES = (
    ("ENT-1", "composición", composicion),
    ("ENT-2", "secciones del README", readme_con_secciones),
    ("ENT-3", "variables explicadas", variables_documentadas),
    ("ENT-4", "archivos citados", archivos_existentes),
    ("ENT-5", "puertos documentados", puertos_documentados),
    ("ENT-6", "verificación cruzada", revision_valida),
    ("ENT-7", "secretos fuera de las imágenes", sin_secretos),
)


def ejecutar() -> bool:
    cumplidas = 0
    for codigo, nombre, comprobacion in COMPROBACIONES:
        try:
            ok, evidencia = comprobacion()
        except Exception as error:
            ok, evidencia = False, f"no se pudo completar la comprobación: {type(error).__name__}"
        print(f"{'PASA ' if ok else 'FALLA'} {codigo} {nombre} -> {evidencia}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
