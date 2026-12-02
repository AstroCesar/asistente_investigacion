"""Revisa archivos, Git y una imagen Docker sin imprimir posibles claves."""

import re
import subprocess
import sys
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_-]{35}")
NOMBRE_SECRETO = re.compile(
    r"[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|CLAVE)", re.IGNORECASE
)
ASIGNACION = re.compile(
    r"\b(?P<nombre>[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD|CLAVE))"
    r"[\"']?[ \t]*(?:=|:)[ \t]*(?P<valor>\"[^\"]*\"|'[^']*'|[^\s#;,]+)",
    re.IGNORECASE,
)
EXTENSIONES = {".py", ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".ps1", ".example"}
CARPETAS_LOCALES = {".venv", "venv", "env", "respaldo_pre_matriz_bloque32_20261123"}


def comando(*argumentos: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            argumentos, cwd=RAIZ, capture_output=True, check=False
        )
    except OSError:
        return subprocess.CompletedProcess(argumentos, 127, b"", b"")


def archivos():
    resultado = comando(
        "git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"
    )
    if resultado.returncode:
        raise RuntimeError("Git no pudo enumerar los archivos")
    rutas = []
    for nombre in resultado.stdout.decode("utf-8", errors="replace").split("\0"):
        if not nombre:
            continue
        ruta_relativa = Path(nombre)
        if ruta_relativa.name == ".env" or any(
            parte in CARPETAS_LOCALES or parte.startswith("respaldo_")
            for parte in ruta_relativa.parts[:-1]
        ):
            continue
        ruta = RAIZ / ruta_relativa
        if ruta.is_file() and ruta.stat().st_size <= 2_000_000 and (
            ruta.suffix.lower() in EXTENSIONES
            or ruta.name in {"Dockerfile", ".dockerignore", ".gitignore"}
        ):
            rutas.append((ruta_relativa, ruta))
    return rutas


def tiene_valor_literal(valor: str, origen: str, en_texto_literal: bool = False) -> bool:
    limpio = valor.strip().strip("\"'")
    if not limpio or limpio.startswith(("$", "{", "os.", "config.", "self.", "None", "null")):
        return False
    if origen.endswith(".py"):
        # Pasar una variable como parámetro no escribe su valor en el archivo.
        return valor.startswith(("\"", "'")) or en_texto_literal
    return True


def hallazgos_en_texto(texto: str, origen: str):
    hallazgos = []
    for numero, linea in enumerate(texto.splitlines(), start=1):
        if CLAVE_GOOGLE.search(linea):
            hallazgos.append(f"{origen}:{numero} posible clave de Google")
        for coincidencia in ASIGNACION.finditer(linea):
            nombre = coincidencia.group("nombre")
            valor = coincidencia.group("valor")
            if origen == "imagen" and nombre == "GPG_KEY" and re.fullmatch(r"[0-9A-Fa-f]{40}", valor):
                # La imagen oficial de Python trae la huella pública de su firma.
                continue
            if (re.search(r"[a-z][A-Z]", nombre)
                    or nombre.lower().endswith("_messages_key")
                    or nombre.upper().startswith("PRECIO_")):
                continue
            anterior = linea[coincidencia.start() - 1] if coincidencia.start() else ""
            en_texto_literal = linea.lstrip().startswith("#") or anterior in {"\"", "'"}
            if tiene_valor_literal(valor, origen, en_texto_literal):
                hallazgos.append(
                    f"{origen}:{numero} asignación a {coincidencia.group('nombre')}"
                )
    return hallazgos


def archivos_limpios():
    hallazgos = []
    # Docker copia servicio/ completo: una variante local de .env ahí sería peligrosa.
    for ruta in (RAIZ / "servicio").rglob(".env*"):
        if ruta.is_file() and ruta.name != ".env.example":
            hallazgos.append(f"{ruta.relative_to(RAIZ)}: archivo de entorno en servicio/")
    try:
        candidatos = archivos()
    except RuntimeError as error:
        return False, str(error)
    for nombre, ruta in candidatos:
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        hallazgos.extend(hallazgos_en_texto(texto, str(nombre)))
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgo(s): {hallazgos[:3]}"
    return True, "ningún valor con forma de secreto"


def env_ignorado():
    protegidos = (".env", ".env.local", "servicio/.env", "servicio/.env.local")
    sin_proteccion = [ruta for ruta in protegidos
                      if comando("git", "check-ignore", "-q", "--", ruta).returncode != 0]
    return not sin_proteccion, (
        "archivos .env y variantes ignorados por Git" if not sin_proteccion
        else f"faltan reglas para: {sin_proteccion}"
    )


def env_no_versionado():
    resultado = comando("git", "ls-files", "-z")
    if resultado.returncode:
        return False, "Git no pudo revisar los archivos versionados"
    archivos_entorno = [
        nombre for nombre in resultado.stdout.decode("utf-8", errors="replace").split("\0")
        if nombre and (Path(nombre).name == ".env" or
                       Path(nombre).name.startswith(".env."))
        and Path(nombre).name != ".env.example"
    ]
    return not archivos_entorno, (
        "Git no sigue archivos .env" if not archivos_entorno
        else f"archivos de entorno versionados: {archivos_entorno}"
    )


def ejemplo_sin_valores():
    ruta = RAIZ / ".env.example"
    if not ruta.is_file():
        return False, "falta .env.example"
    nombres = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        nombre, separador, valor = linea.partition("=")
        if separador and NOMBRE_SECRETO.fullmatch(nombre.strip()) and valor.strip():
            nombres.append(nombre.strip())
    if nombres:
        return False, f"variables de secreto con valor: {nombres}"
    return True, ".env.example existe sin valores de secreto"


def imagen_limpia(imagen: str | None):
    if not imagen:
        return False, "indica el nombre de la imagen para revisarla"
    entorno = comando(
        "docker", "image", "inspect", "-f",
        "{{range .Config.Env}}{{println .}}{{end}}", imagen,
    )
    historial = comando(
        "docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen
    )
    if entorno.returncode or historial.returncode:
        return False, "no se pudo revisar la imagen indicada"
    archivos_entorno = comando(
        "docker", "run", "--rm", "--network", "none", "--entrypoint", "python",
        imagen, "-c",
        "from pathlib import Path; print(sum(1 for p in Path('/app').rglob('.env*') if p.is_file() and p.name != '.env.example'))",
    )
    if archivos_entorno.returncode:
        return False, "no se pudo revisar el contenido de /app"
    try:
        cantidad_archivos = int(archivos_entorno.stdout.strip())
    except ValueError:
        return False, "respuesta inesperada al revisar /app"
    texto = (entorno.stdout + b"\n" + historial.stdout).decode(
        "utf-8", errors="replace"
    )
    cantidad = len(hallazgos_en_texto(texto, "imagen"))
    if cantidad or cantidad_archivos:
        return False, f"la imagen guarda {cantidad} valor(es) sospechosos y {cantidad_archivos} archivo(s) .env"
    return True, "la imagen no guarda valores de secreto"


def ejecutar(imagen: str | None = None) -> bool:
    comprobaciones = [
        ("SEC-1", "archivos sin secretos", archivos_limpios),
        ("SEC-2", ".env ignorado por Git", env_ignorado),
        ("SEC-3", ".env fuera del repositorio", env_no_versionado),
        ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
        ("SEC-5", "imagen sin secretos", lambda: imagen_limpia(imagen)),
    ]
    cumplidas = 0
    for identificador, descripcion, prueba in comprobaciones:
        correcto, evidencia = prueba()
        print(f"{'PASA ' if correcto else 'FALLA'} {identificador} {descripcion} -> {evidencia}")
        cumplidas += correcto
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    sys.exit(0 if ejecutar(sys.argv[1] if len(sys.argv) > 1 else None) else 1)
