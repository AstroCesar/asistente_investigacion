"""Comprueba plan, contratos, aislamiento, ejecución y defectos del bloque 39."""

import ast
import re
import subprocess
import sys
from pathlib import Path


PLAN = Path("docs/pruebas_parciales.md")
COLUMNAS = ("Componente", "Entrada", "Salida", "Doble", "Archivo",
            "Defecto introducido", "Detectado")
PATRONES_PROHIBIDOS = {
    r"^\s*(?:import|from)\s+(?:httpx|requests|socket|urllib|subprocess)\b": "red o procesos",
    r"^\s*(?:import|from)\s+docker\b": "Docker",
    r"\bTestClient\b": "cliente HTTP de FastAPI",
    r"\bservicio\.main\b|from servicio import .*\bmain\b": "aplicación completa",
    r"\bos\.environ\b|\bos\.getenv\b|dotenv": "entorno real",
}


def filas() -> list[dict[str, str]]:
    if not PLAN.is_file():
        return []
    encontradas = []
    for linea in PLAN.read_text(encoding="utf-8").splitlines():
        if not linea.startswith("|"):
            continue
        celdas = [celda.strip() for celda in linea.strip().strip("|").split("|")]
        if len(celdas) != len(COLUMNAS) or celdas[0] == "Componente":
            continue
        if set(celdas[0]) <= set("-: "):
            continue
        encontradas.append(dict(zip(COLUMNAS, celdas)))
    return encontradas


def archivos_de_prueba() -> list[Path]:
    return [Path(fila["Archivo"]) for fila in filas()]


def plan_completo() -> tuple[bool, str]:
    if not PLAN.is_file():
        return False, f"no existe {PLAN}"
    datos = filas()
    if len(datos) < 4:
        return False, f"hay {len(datos)} componentes; mínimo 4"
    problemas = []
    for fila in datos:
        if any(not fila[columna] for columna in COLUMNAS[:5]):
            problemas.append(f"{fila['Componente']}: hay celdas vacías")
        ruta = Path(fila["Archivo"])
        if ruta.parent != Path("tests/parciales") or not ruta.is_file():
            problemas.append(f"{fila['Componente']}: no existe {ruta}")
    return not problemas, "; ".join(problemas) if problemas else f"{len(datos)} componentes con archivos"


def pruebas_suficientes() -> tuple[bool, str]:
    problemas = []
    archivos = archivos_de_prueba()
    if not archivos:
        return False, "el plan no tiene archivos"
    for archivo in archivos:
        if not archivo.is_file():
            problemas.append(f"falta {archivo}")
            continue
        try:
            arbol = ast.parse(archivo.read_text(encoding="utf-8"))
        except SyntaxError:
            problemas.append(f"{archivo.name}: sintaxis inválida")
            continue
        nombres = [nodo.name for nodo in arbol.body if isinstance(nodo, ast.FunctionDef)
                   and nodo.name.startswith("test_")]
        if len(nombres) < 3:
            problemas.append(f"{archivo.name}: {len(nombres)} prueba(s)")
        if not any(nombre.startswith("test_contrato") for nombre in nombres):
            problemas.append(f"{archivo.name}: sin test_contrato")
    return not problemas, "; ".join(problemas) if problemas else f"{len(archivos)} archivos con 3+ pruebas y contrato"


def pruebas_aisladas() -> tuple[bool, str]:
    problemas = []
    archivos = archivos_de_prueba()
    if not archivos:
        return False, "el plan no tiene archivos"
    for archivo in archivos:
        if not archivo.is_file():
            continue
        for numero, linea in enumerate(archivo.read_text(encoding="utf-8").splitlines(), 1):
            for patron, motivo in PATRONES_PROHIBIDOS.items():
                if re.search(patron, linea):
                    problemas.append(f"{archivo.name}:{numero} usa {motivo}")
    return not problemas, "; ".join(problemas) if problemas else "sin red, Docker, cliente HTTP ni entorno real"


def pruebas_pasan() -> tuple[bool, str]:
    archivos = archivos_de_prueba()
    if not archivos:
        return False, "el plan no tiene archivos"
    problemas = []
    total = 0
    for archivo in archivos:
        if not archivo.is_file():
            problemas.append(f"falta {archivo}")
            continue
        resultado = subprocess.run(
            [sys.executable, "-m", "pytest", str(archivo), "-q", "--disable-warnings"],
            capture_output=True, text=True, timeout=90,
        )
        resumen = re.search(r"(\d+) passed", resultado.stdout)
        if resultado.returncode != 0 or resumen is None:
            problemas.append(f"{archivo.name}: pytest terminó con código {resultado.returncode}")
        else:
            total += int(resumen.group(1))
    return not problemas, "; ".join(problemas) if problemas else f"pasan {total} pruebas"


def defectos_detectados() -> tuple[bool, str]:
    datos = filas()
    if not datos:
        return False, "el plan no tiene componentes"
    problemas = [fila["Componente"] for fila in datos
                if fila["Defecto introducido"] in ("", "pendiente")
                or fila["Detectado"].casefold() not in ("si", "sí")]
    return not problemas, "; ".join(problemas) if problemas else f"{len(datos)} defectos detectados"


COMPROBACIONES = (
    ("PAR-1", "plan con sus componentes y archivos", plan_completo),
    ("PAR-2", "3+ pruebas y una de contrato", pruebas_suficientes),
    ("PAR-3", "pruebas aisladas", pruebas_aisladas),
    ("PAR-4", "las pruebas pasan", pruebas_pasan),
    ("PAR-5", "cada defecto fue detectado", defectos_detectados),
)


def ejecutar() -> bool:
    if Path.cwd() != Path(__file__).resolve().parent:
        print("Ejecuta el verificador desde la raíz del repositorio.")
        return False
    cumplidas = 0
    for nombre, descripcion, prueba in COMPROBACIONES:
        try:
            ok, detalle = prueba()
        except Exception as error:
            ok, detalle = False, type(error).__name__
        print(f"{'PASA ' if ok else 'FALLA'} {nombre} {descripcion} -> {detalle}")
        cumplidas += ok
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar() else 1)
