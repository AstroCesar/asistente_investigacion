"""Registra una corrida de la API y la interfaz sin borrar las notas manuales.

Uso: python registrar_ejecucion.py
Requiere los dos servicios de Docker Compose levantados.
"""

import datetime as dt
import json
import os
import platform
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import httpx2

import ejecutar_escenarios as ee
from buscar_secretos import ASIGNACION, CLAVE_GOOGLE


RAIZ = Path(__file__).resolve().parent
REGISTRO = RAIZ / "docs/registro_ejecucion.md"
BITACORA = RAIZ / "docs/bitacora_ajustes.md"
INICIO = "<!-- AUTO:INICIO -->"
FIN = "<!-- AUTO:FIN -->"

# Declaración de las piezas que intervienen en ESTA ruta, no en el RAG aparte.
DETALLE_MODELO = {
    "simulado": "reglas de práctica en servicio/logica.py",
    "respaldo": "las mismas reglas de práctica, activadas con permiso explícito",
    "real": "Gemini interpreta y responde con pasajes del catálogo persistente de Chroma",
}


def componentes_ejecucion(modelo: str, revision: bool = False) -> tuple:
    componentes = [
        ("Interfaz", "real", "contenedor interfaz de las imágenes indicadas en esta ejecución"),
        ("API", "real", "contenedor api de las imágenes indicadas en esta ejecución"),
        ("Carga de documentos", "real", "TXT y Markdown en índice persistente" if modelo == "real" else "texto temporal en memoria"),
        ("Datos de prueba", "simulado", "plan_transito.txt y registro_sesion.md; notas de ensayo, no papers científicos"),
    ]
    if modelo == "real":
        componentes.append(("Recuperación", "real", "Chroma; palabras e identificadores combinados con embeddings"))
        if revision:
            componentes.append(("Revisión de evidencia", "real", "Gemini revisa las partes de la pregunta antes de redactar; la aplicación valida sus referencias"))
    componentes.append(("Modo de consulta", modelo, DETALLE_MODELO[modelo]))
    return tuple(componentes)

PARTE_MANUAL = """## Qué se observó

[COMPLETAR] Describe lo observado en esta ejecución, incluidos fallos y tiempos que se hayan medido.

## Qué no se probó

[COMPLETAR] Distingue los componentes reales, los datos simulados y cualquier respaldo utilizado. Conserva aquí los límites de esta corrida.

## Siguiente paso

[COMPLETAR] Indica una acción concreta que se desprenda de la ejecución, sin prometer resultados que no se hayan probado.
"""


def comando(*args: str, env=None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=RAIZ, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", check=False, env=env)


def codigo_git() -> str:
    rev = comando("git", "rev-parse", "--short", "HEAD")
    if rev.returncode:
        raise RuntimeError("Git no pudo identificar el commit")
    estado = comando(
        "git", "status", "--porcelain", "--", ".", ":(exclude)docs/registro_ejecucion.md"
    )
    if estado.returncode:
        raise RuntimeError("Git no pudo comprobar los cambios pendientes")
    marca = "con cambios sin confirmar" if estado.stdout.strip() else "sin cambios"
    return f"{rev.stdout.strip()} ({marca})"


def imagenes_sanas() -> str:
    resultado = comando("docker", "compose", "ps", "--format", "json")
    if resultado.returncode:
        raise RuntimeError("Docker Compose no pudo consultar los servicios")
    salida = resultado.stdout.strip()
    if not salida:
        raise RuntimeError("Docker Compose no muestra servicios en ejecución")
    try:
        datos = json.loads(salida) if salida.startswith("[") else [json.loads(l) for l in salida.splitlines()]
    except (ValueError, TypeError) as error:
        raise RuntimeError("Docker Compose devolvió un estado ilegible") from error
    if isinstance(datos, dict):
        datos = [datos]
    servicios = {fila.get("Service"): fila for fila in datos}
    if set(servicios) != {"api", "interfaz"}:
        raise RuntimeError("Deben estar levantados api e interfaz")
    for nombre, fila in servicios.items():
        if fila.get("Health") != "healthy" or fila.get("State") != "running":
            raise RuntimeError(f"{nombre} no figura sano en Docker Compose")
    return ", ".join(f"{servicios[n]['Image']} (healthy)" for n in ("api", "interfaz"))


def comprobar_salud() -> None:
    for nombre, base in (("api", ee.API), ("interfaz", ee.INTERFAZ)):
        try:
            respuesta = httpx2.get(base + "/salud", timeout=5)
            sano = respuesta.status_code == 200 and respuesta.json().get("estado") == "ok"
        except (httpx2.HTTPError, ValueError, AttributeError):
            sano = False
        if not sano:
            raise RuntimeError(f"{nombre} no responde correctamente en /salud")


def modelo_activo() -> str:
    try:
        respuesta = httpx2.get(ee.API + "/salud", timeout=5)
        respuesta.raise_for_status()
        nombre = respuesta.json().get("modelo_activo")
    except (httpx2.HTTPError, ValueError, AttributeError) as error:
        raise RuntimeError("No se pudo consultar el modo activo de la API") from error
    if nombre not in DETALLE_MODELO:
        raise RuntimeError("La API devolvió un modo activo desconocido")
    return nombre


def pruebas() -> tuple[int, int, int]:
    entorno = os.environ.copy()
    for nombre in ("API_KEY", "MODELO", "PERMITIR_RESPALDO", "RAG_HABILITADO", "RAG_CATALOGO", "RAG_DIRECTORIO", "RAG_VERIFICAR_EVIDENCIA"):
        entorno.pop(nombre, None)
    entorno["API_KEY"] = ""
    entorno["PYTHONUTF8"] = "1"
    resultado = comando(sys.executable, "-m", "pytest", "-q", env=entorno)
    texto = resultado.stdout + resultado.stderr
    pasan = re.search(r"(\d+) passed", texto)
    fallan = re.search(r"(\d+) failed", texto)
    omitidas = re.search(r"(\d+) skipped", texto)
    if resultado.returncode not in (0, 1) or not pasan or (resultado.returncode == 1 and not fallan):
        raise RuntimeError("pytest no terminó con un resumen válido; revisa su salida en la terminal")
    return (
        int(pasan.group(1)),
        int(fallan.group(1)) if fallan else 0,
        int(omitidas.group(1)) if omitidas else 0,
    )


def verificador() -> tuple[int, int, list]:
    with tempfile.TemporaryDirectory(prefix="b41_medicion_") as temporal:
        destino = Path(temporal) / "medicion.json"
        resultado = comando(sys.executable, "verificar_ejecucion.py", "--salida-json", str(destino))
        if not destino.is_file():
            raise RuntimeError("El verificador no dejó su medición actual")
        datos = json.loads(destino.read_text(encoding="utf-8"))
    texto = resultado.stdout + resultado.stderr
    resumen = re.search(r"(\d+) de (\d+) comprobaciones cumplidas", texto)
    if resultado.returncode not in (0, 1) or not resumen:
        raise RuntimeError("verificar_ejecucion.py no terminó con un resumen válido")
    if (datos.get("cumplidas"), datos.get("total")) != (int(resumen.group(1)), int(resumen.group(2))):
        raise RuntimeError("Las cifras del verificador no coinciden con su medición")
    primera, segunda = datos.get("primera"), datos.get("segunda")
    if not isinstance(primera, list) or not isinstance(segunda, list):
        raise RuntimeError("Faltan las dos corridas independientes")
    if {r["id"] for r in primera} != {e["id"] for e in ee.ESCENARIOS}:
        raise RuntimeError("La corrida medida no contiene los escenarios actuales")
    evidencia = RAIZ / "docs/evidencia_b41/medicion_cierre.md"
    evidencia.parent.mkdir(parents=True, exist_ok=True)
    evidencia.write_text("# Medición del verificador de ejecución\n\nDos corridas HTTP independientes. "
        "La primera también alimenta la tabla automática del registro; no es una respuesta reutilizada del modelo.\n\n```json\n"
        + json.dumps(datos, ensure_ascii=False, indent=2) + "\n```\n", encoding="utf-8")
    return int(resumen.group(1)), int(resumen.group(2)), primera


def iteraciones() -> tuple[int, int]:
    if not BITACORA.is_file():
        raise RuntimeError("Falta docs/bitacora_ajustes.md")
    from verificar_ejecucion import leer_bitacora

    filas, problemas = leer_bitacora()
    if problemas:
        raise RuntimeError("La tabla de la bitácora no se pudo leer")
    return len(filas), sum(f["Decisión"] == "conservar" for f in filas)


def limpiar_celda(texto: str) -> str:
    return str(texto).replace("|", "\\|").replace("\n", " ").replace("\r", " ")


def revision_en_ejecucion(modelo: str) -> bool:
    if modelo != "real":
        return False
    resultado = comando("docker", "compose", "exec", "-T", "api", "python", "-c",
                        "from servicio import config; print(config.revisar_evidencia())")
    if resultado.returncode or resultado.stdout.strip() not in {"True", "False"}:
        raise RuntimeError("No se pudo comprobar la revisión de evidencia en la API")
    return resultado.stdout.strip() == "True"


def zona_automatica() -> str:
    comprobar_salud()
    modelo = modelo_activo()
    revision = revision_en_ejecucion(modelo)
    imagenes = imagenes_sanas()
    commit = codigo_git()
    pasan, fallan, omitidas = pruebas()
    verificadas, total_verificaciones, resultados = verificador()
    hechas, conservadas = iteraciones()
    if len(resultados) != len(ee.ESCENARIOS) or any(r["estado"] == 0 for r in resultados):
        raise RuntimeError("Los escenarios no terminaron por la interfaz; no se escribió el registro")
    cumplidos = sum(not r["motivos"] for r in resultados)
    ahora = dt.datetime.now(dt.timezone.utc)
    lineas = [
        "## Ejecución", "", "| Campo | Valor |", "|---|---|",
        f"| Fecha (UTC) | {ahora:%Y-%m-%d %H:%M:%S} |",
        f"| Commit del código | {commit} |",
        f"| Python local (verificador) | {platform.python_version()} |",
        f"| Imágenes | {limpiar_celda(imagenes)} |",
        f"| Pausa entre escenarios | {limpiar_celda(os.getenv('ESCENARIOS_PAUSA_SEGUNDOS', '0'))} segundos; fuera de la latencia HTTP |",
        "| Comando de escenarios | `python ejecutar_escenarios.py --destino interfaz` |",
        "", "## Componentes", "", "| Componente | Modo | Detalle |", "|---|---|---|",
    ]
    componentes = componentes_ejecucion(modelo, revision)
    lineas.extend(f"| {c} | {m} | {d} |" for c, m, d in componentes)
    lineas.extend([
        "", "## Resultados", "",
        f"- Escenarios: {cumplidos} de {len(resultados)} cumplidos por la interfaz.",
        f"- Pruebas automáticas: {pasan} pasan, {fallan} fallan, {omitidas} omitidas.",
        f"- Verificador de ejecución: {verificadas} de {total_verificaciones} comprobaciones cumplidas.",
        f"- Ajustes: {hechas} iteraciones, {conservadas} conservadas (ver docs/bitacora_ajustes.md).",
        "", "| Escenario | Categoría | Resultado |", "|---|---|---|",
    ])
    for r in resultados:
        detalle = "pasa" if not r["motivos"] else "; ".join(r["motivos"])
        lineas.append(f"| {limpiar_celda(r['id'])} | {limpiar_celda(r['categoria'])} | {limpiar_celda(detalle)} |")
    return "\n".join(lineas)


def con_forma_de_secreto(texto: str) -> bool:
    return bool(CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto))


def armar(zona: str, previo: str) -> str:
    if not previo:
        return f"# Registro de ejecución\n\n{INICIO}\n{zona}\n{FIN}\n\n{PARTE_MANUAL}"
    if previo.count(INICIO) != 1 or previo.count(FIN) != 1:
        raise ValueError("Faltan marcas únicas de la zona automática; no se tocaron las notas")
    antes, resto = previo.split(INICIO, 1)
    _, despues = resto.split(FIN, 1)
    if previo.index(INICIO) > previo.index(FIN):
        raise ValueError("Las marcas están invertidas; no se tocó el registro")
    return f"{antes}{INICIO}\n{zona}\n{FIN}{despues}"


def main() -> int:
    try:
        zona = zona_automatica()
        previo = REGISTRO.read_text(encoding="utf-8") if REGISTRO.exists() else ""
        texto = armar(zona, previo)
        if con_forma_de_secreto(texto):
            raise RuntimeError("El registro tiene forma de secreto; no se escribió")
        REGISTRO.parent.mkdir(parents=True, exist_ok=True)
        temporal = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=REGISTRO.parent,
                                             prefix=".registro_ejecucion_", suffix=".tmp",
                                             delete=False) as archivo:
                archivo.write(texto)
                temporal = Path(archivo.name)
            os.replace(temporal, REGISTRO)
        finally:
            if temporal and temporal.exists():
                temporal.unlink()
    except (RuntimeError, ValueError, OSError) as error:
        print(f"No se escribió el registro: {error}")
        return 1
    print("Registro escrito en docs/registro_ejecucion.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
