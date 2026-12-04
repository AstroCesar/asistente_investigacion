"""Cambia una línea en una copia mínima y comprueba si falla su prueba parcial.

Uso: python verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA
Ejecutar desde la raíz del repositorio. Nunca copia .env, índices ni respaldos.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
MODULOS = (
    "cliente.py", "cliente_reintento.py", "corpus_practica.py",
    "indexar_corpus.py", "recuperacion.py", "registro_prompts.py",
    "estado_prompt.py", "logging_rag.py", "servicio_rag.py",
)


def archivos_necesarios() -> set[Path]:
    archivos = {Path(nombre) for nombre in MODULOS}
    for carpeta in ("servicio", "src", "tests/parciales"):
        archivos.update(ruta.relative_to(RAIZ) for ruta in (RAIZ / carpeta).glob("*.py"))
    return archivos


def ruta_permitida(valor: str, permitidas: set[Path]) -> Path | None:
    ruta = Path(valor)
    if ruta.is_absolute() or ".." in ruta.parts or ruta.suffix != ".py":
        return None
    ruta = Path(*ruta.parts)
    return ruta if ruta in permitidas and (RAIZ / ruta).is_file() else None


def entorno_de_prueba(copia: Path) -> dict[str, str]:
    permitidas = {"PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "COMSPEC", "PATHEXT"}
    entorno = {nombre: valor for nombre, valor in os.environ.items()
               if nombre.upper() in permitidas}
    entorno["PYTHONPATH"] = str(copia)
    entorno["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    entorno["PYTHONDONTWRITEBYTECODE"] = "1"
    entorno["HOME"] = str(copia)
    entorno["USERPROFILE"] = str(copia)
    return entorno


def verificar(archivo: str, viejo: str, nuevo: str, prueba: str) -> int:
    if Path.cwd().resolve() != RAIZ:
        print("ERROR ejecuta este script desde la raíz del repositorio")
        return 2
    permitidas = archivos_necesarios()
    origen = ruta_permitida(archivo, permitidas)
    prueba_rel = ruta_permitida(prueba, permitidas)
    if origen is None or prueba_rel is None or prueba_rel.parent != Path("tests/parciales"):
        print("ERROR el módulo o la prueba no están en la lista mínima de archivos permitidos")
        return 2
    texto = (RAIZ / origen).read_text(encoding="utf-8")
    veces = texto.count(viejo)
    if not viejo or viejo == nuevo or veces != 1:
        print(f"ERROR el cambio debe ser distinto y aparecer exactamente una vez; aparece {veces}")
        return 2

    with tempfile.TemporaryDirectory(prefix="defecto-b39-") as temporal:
        copia = Path(temporal)
        for relativa in permitidas:
            destino = copia / relativa
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(RAIZ / relativa, destino)
        comando = [sys.executable, "-m", "pytest", str(prueba_rel), "-q", "--tb=no"]
        entorno = entorno_de_prueba(copia)
        try:
            base = subprocess.run(
                comando, cwd=copia, env=entorno, capture_output=True,
                text=True, timeout=90,
            )
            if base.returncode != 0 or not re.search(r"\d+ passed", base.stdout):
                print("ERROR las pruebas ya fallan en la copia sin el defecto")
                return 2
            (copia / origen).write_text(texto.replace(viejo, nuevo, 1), encoding="utf-8")
            resultado = subprocess.run(
                comando, cwd=copia, env=entorno, capture_output=True,
                text=True, timeout=90,
            )
        except subprocess.TimeoutExpired:
            print("ERROR la prueba excedió 90 segundos")
            return 2
    fallos = re.findall(r"^FAILED (\S+)", resultado.stdout, re.MULTILINE)
    print(f"Defecto en {origen}; prueba: {prueba_rel}")
    if fallos and resultado.returncode != 0:
        print(f"DETECTADO: fallan {len(fallos)} prueba(s)")
        for fallo in fallos:
            print(" ", fallo.split("::")[-1])
        return 0
    if resultado.returncode != 0:
        print("ERROR pytest no terminó en fallos de aserción; revisar colección o importaciones")
        return 2
    print("NO DETECTADO: las pruebas siguen pasando")
    return 1


if __name__ == "__main__":
    if len(sys.argv) != 5:
        print(__doc__)
        raise SystemExit(2)
    raise SystemExit(verificar(*sys.argv[1:]))
