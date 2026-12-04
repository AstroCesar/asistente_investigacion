"""Comprueba las seis reglas del registro sin arrancar Docker.

Uso: python verificar_registro.py
REG-4 exige también que todos los escenarios pasen, como pide el cierre
de la actividad; una tabla coherente con fallas no basta para entregarla.
"""

import re
import subprocess
from collections import Counter
from pathlib import Path

from buscar_secretos import ASIGNACION, CLAVE_GOOGLE
from escenarios import ESCENARIOS


RAIZ = Path(__file__).resolve().parent
REGISTRO = RAIZ / "docs/registro_ejecucion.md"
INICIO, FIN = "<!-- AUTO:INICIO -->", "<!-- AUTO:FIN -->"
SECCIONES = ("Qué se observó", "Qué no se probó", "Siguiente paso")
MINIMO_CARACTERES = 40
COMMIT = re.compile(r"^\| Commit del código \| ([0-9a-f]{7,40}) \(([^)]*)\) \|$", re.M)
CIFRA = re.compile(r"^- Escenarios: (\d+) de (\d+) cumplidos", re.M)
PRUEBAS = re.compile(r"^- Pruebas automáticas: (\d+) pasan, (\d+) fallan(?:, (\d+) omitidas)?", re.M)
EJECUCION = re.compile(r"^- Verificador de ejecución: (\d+) de (\d+) comprobaciones cumplidas", re.M)


def git(*args: str) -> tuple[int, str]:
    resultado = subprocess.run(
        ["git", *args], cwd=RAIZ, capture_output=True, text=True,
        encoding="utf-8", errors="replace", check=False,
    )
    return resultado.returncode, resultado.stdout.strip()


def zonas(texto: str) -> tuple[str, str]:
    if texto.count(INICIO) != 1 or texto.count(FIN) != 1:
        raise ValueError("se necesita una sola pareja de marcas AUTO:INICIO / AUTO:FIN")
    if texto.index(INICIO) >= texto.index(FIN):
        raise ValueError("las marcas automáticas están invertidas")
    _, resto = texto.split(INICIO, 1)
    automatico, manual = resto.split(FIN, 1)
    return automatico, manual


def seccion(texto: str, titulo: str) -> str | None:
    patron = rf"^## {re.escape(titulo)}[ \t]*\n(.*?)(?=^## |\Z)"
    coincidencias = list(re.finditer(patron, texto, re.M | re.S))
    return coincidencias[0].group(1).strip() if len(coincidencias) == 1 else None


def tabla(texto: str, titulo: str, cabecera: tuple[str, ...]) -> list[list[str]]:
    cuerpo = seccion(texto, titulo)
    if cuerpo is None:
        raise ValueError(f"falta la sección única {titulo}")
    filas = []
    encontrada = False
    cerrada = False
    for linea in cuerpo.splitlines():
        if not linea.startswith("|"):
            if encontrada:
                cerrada = True
            continue
        if cerrada:
            raise ValueError(f"hay más de una tabla o filas sueltas en {titulo}")
        celdas = [c.strip() for c in re.split(r"(?<!\\)\|", linea)[1:-1]]
        if tuple(celdas) == cabecera:
            if encontrada:
                raise ValueError(f"la tabla de {titulo} tiene la cabecera repetida")
            encontrada = True
            continue
        if not encontrada:
            continue
        if all(re.fullmatch(r"[-:]+", c) for c in celdas):
            continue
        if len(celdas) != len(cabecera) or not all(celdas):
            raise ValueError(f"hay una fila incompleta en {titulo}")
        filas.append(celdas)
    if not encontrada or not filas:
        raise ValueError(f"falta la tabla con datos de {titulo}")
    return filas


def estructura(texto: str) -> tuple[bool, str]:
    try:
        automatico, manual = zonas(texto)
    except ValueError as error:
        return False, str(error)
    problemas = []
    for titulo in SECCIONES:
        if seccion(manual, titulo) is None:
            problemas.append(f"falta la sección manual única '{titulo}' debajo de AUTO:FIN")
        if re.search(rf"^## {re.escape(titulo)}[ \t]*$", automatico, re.M):
            problemas.append(f"'{titulo}' quedó dentro de la zona automática")
    for titulo in ("Ejecución", "Componentes", "Resultados"):
        if seccion(automatico, titulo) is None:
            problemas.append(f"falta la sección automática única '{titulo}'")
    return (False, "; ".join(problemas)) if problemas else (True, "zona automática y tres secciones manuales")


def manual_completo(texto: str) -> tuple[bool, str]:
    _, manual = zonas(texto)
    problemas = []
    for titulo in SECCIONES:
        cuerpo = seccion(manual, titulo) or ""
        if "[COMPLETAR]" in cuerpo.upper():
            problemas.append(f"'{titulo}' sigue sin completar")
        elif len(cuerpo) < MINIMO_CARACTERES:
            problemas.append(f"'{titulo}' tiene menos de {MINIMO_CARACTERES} caracteres")
    return (False, "; ".join(problemas)) if problemas else (True, "las tres secciones están escritas")


def solo_documentacion(ruta: str) -> bool:
    # Los datos de ensayo y scripts que viven en docs/ sí afectan la ejecución.
    return (
        ruta.startswith("docs/")
        and not ruta.startswith("docs/datos_prueba/")
        and ruta != "docs/bitacora_ajustes.md"
        and Path(ruta).suffix.lower() in {".md", ".png", ".jpg", ".jpeg", ".svg"}
    )


def commit_vigente(texto: str) -> tuple[bool, str]:
    automatico, _ = zonas(texto)
    coincidencias = list(COMMIT.finditer(automatico))
    if len(coincidencias) != 1:
        return False, "se necesita un único commit del código"
    hash_, estado = coincidencias[0].groups()
    if estado != "sin cambios":
        return False, "la ejecución declara cambios sin confirmar; falta fijar el código cuando cerremos la etapa"
    codigo, _ = git("cat-file", "-e", f"{hash_}^{{commit}}")
    if codigo:
        return False, "el commit registrado no existe en este repositorio"
    codigo, _ = git("merge-base", "--is-ancestor", hash_, "HEAD")
    if codigo:
        return False, "el commit registrado no pertenece a la historia actual de HEAD"
    # Sin HEAD como extremo: incluye también cambios preparados y del directorio de trabajo.
    codigo, cambios = git("diff", "--name-only", "-z", hash_, "--")
    if codigo:
        return False, "Git no pudo comparar el código con el commit registrado"
    codigo, nuevos = git("ls-files", "--others", "--exclude-standard", "-z")
    if codigo:
        return False, "Git no pudo comprobar los archivos nuevos"
    pendientes = [r for r in (cambios + "\0" + nuevos).split("\0") if r and not solo_documentacion(r)]
    if pendientes:
        return False, f"hay {len(set(pendientes))} archivo(s) de código o datos distintos del commit registrado"
    return True, f"{hash_} sigue siendo el código actual"


def cifras_coherentes(texto: str) -> tuple[bool, str]:
    automatico, _ = zonas(texto)
    cifras, pruebas = list(CIFRA.finditer(automatico)), list(PRUEBAS.finditer(automatico))
    if len(cifras) != 1 or len(pruebas) != 1:
        return False, "faltan cifras únicas de escenarios o de pruebas"
    cumplidos, total = map(int, cifras[0].groups())
    filas = tabla(automatico, "Resultados", ("Escenario", "Categoría", "Resultado"))
    esperados = {e["id"]: e["categoria"] for e in ESCENARIOS}
    problemas = []
    if len(esperados) != len(ESCENARIOS):
        problemas.append("escenarios.py tiene IDs repetidos")
    ids = [f[0] for f in filas]
    if Counter(ids) != Counter(e["id"] for e in ESCENARIOS):
        problemas.append("los IDs de la tabla no coinciden exactamente con escenarios.py")
    if any(esperados.get(id_) != categoria for id_, categoria, _ in filas):
        problemas.append("hay categorías que no coinciden con escenarios.py")
    pasan = sum(resultado == "pasa" for _, _, resultado in filas)
    if total != len(ESCENARIOS) or total == 0:
        problemas.append("el total no coincide con el conjunto de escenarios")
    if (len(filas), pasan) != (total, cumplidos):
        problemas.append(f"la tabla suma {pasan} de {len(filas)} y la cifra dice {cumplidos} de {total}")
    if not 0 <= cumplidos <= total:
        problemas.append("la cifra de escenarios cumplidos está fuera del total")
    elif cumplidos < total:
        problemas.append(f"quedan {total - cumplidos} escenario(s) sin cumplir; el cierre exige todos")
    pasan_pruebas, fallan_pruebas = map(int, pruebas[0].groups()[:2])
    if pasan_pruebas == 0 or fallan_pruebas:
        problemas.append("faltan pruebas aprobadas o hay pruebas que fallan")
    ejecuciones = list(EJECUCION.finditer(automatico))
    if ejecuciones and (len(ejecuciones) != 1 or tuple(map(int, ejecuciones[0].groups())) != (5, 5)):
        problemas.append("el verificador de ejecución registrado todavía no da 5 de 5")
    if problemas:
        return False, "; ".join(problemas)
    omitidas = int(pruebas[0].group(3) or 0)
    return True, f"{cumplidos} de {total}; {pasan_pruebas} pruebas pasan, {omitidas} omitidas"


def respaldos_declarados(texto: str) -> tuple[bool, str]:
    automatico, manual = zonas(texto)
    filas = tabla(automatico, "Componentes", ("Componente", "Modo", "Detalle"))
    if len({nombre.casefold() for nombre, _, _ in filas}) != len(filas):
        return False, "hay nombres de componente repetidos"
    if any(modo not in {"real", "simulado", "respaldo"} for _, modo, _ in filas):
        return False, "hay un modo de componente que no es real, simulado o respaldo"
    componentes = [nombre for nombre, modo, _ in filas if modo == "respaldo"]
    if not componentes:
        return True, "no se declaró ningún respaldo en esta ejecución"
    limites = (seccion(manual, "Qué no se probó") or "").casefold()
    faltan = [nombre for nombre in componentes if nombre.casefold() not in limites]
    if "respaldo" not in limites or faltan:
        return False, "'Qué no se probó' debe nombrar cada componente usado y la palabra respaldo"
    if not (RAIZ / "docs/respaldos.md").is_file():
        return False, "falta docs/respaldos.md con la activación y la condición de retiro"
    return True, f"{len(componentes)} componente(s) con respaldo, declarados en el registro"


def sin_secretos(texto: str) -> tuple[bool, str]:
    if CLAVE_GOOGLE.search(texto) or ASIGNACION.search(texto):
        return False, "el registro tiene forma de secreto; no se muestra el valor"
    codigo, versionados = git("ls-files", "-z")
    if codigo:
        return False, "Git no pudo comprobar los archivos de entorno versionados"
    for ruta in versionados.split("\0"):
        nombre = Path(ruta).name
        if nombre == ".env" or (nombre.startswith(".env.") and nombre != ".env.example"):
            return False, "Git sigue un archivo de entorno que debe quedar fuera del repositorio"
    return True, "ningún valor con forma de secreto; .env y sus variantes no están versionados"


COMPROBACIONES = (
    ("REG-1", "estructura del registro", estructura),
    ("REG-2", "secciones manuales escritas", manual_completo),
    ("REG-3", "commit vigente", commit_vigente),
    ("REG-4", "cifras y ejecución completa", cifras_coherentes),
    ("REG-5", "respaldos declarados", respaldos_declarados),
    ("REG-6", "sin secretos", sin_secretos),
)


def ejecutar() -> int:
    try:
        texto = REGISTRO.read_text(encoding="utf-8")
    except OSError:
        print("FALLA REG-1 no se pudo leer docs/registro_ejecucion.md")
        return 1
    cumplidas = 0
    for codigo, descripcion, prueba in COMPROBACIONES:
        try:
            ok, detalle = prueba(texto)
        except (ValueError, OSError):
            ok, detalle = False, "no se pudo comprobar esta regla; revisa la estructura del registro o Git"
        print(f"{'PASA ' if ok else 'FALLA'} {codigo} {descripcion} -> {detalle}")
        cumplidas += ok
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} comprobaciones cumplidas")
    return 0 if cumplidas == len(COMPROBACIONES) else 1


if __name__ == "__main__":
    raise SystemExit(ejecutar())
