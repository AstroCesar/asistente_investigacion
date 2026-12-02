"""Comprueba las siete reglas del Dockerfile de este servicio."""

import re
import sys
from fnmatch import fnmatchcase
from pathlib import Path


RAIZ = Path(__file__).resolve().parent
SECRETOS = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)
IGNORAR_MINIMO = (".env", ".git", ".venv")


def leer(ruta: Path) -> str | None:
    try:
        return ruta.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None


def instrucciones(texto: str) -> list[tuple[str, str]]:
    """Une continuaciones de línea y devuelve las instrucciones útiles."""
    resultado = []
    pendiente = ""
    for linea in texto.splitlines():
        parte = linea.strip()
        if not parte or parte.startswith("#"):
            continue
        if parte.endswith("\\"):
            pendiente += parte[:-1].rstrip() + " "
            continue
        completa = pendiente + parte
        pendiente = ""
        nombre, _, argumentos = completa.partition(" ")
        resultado.append((nombre.upper(), argumentos.strip()))
    if pendiente:
        resultado.append(("INCOMPLETA", pendiente.strip()))
    return resultado


def incluido_en_contexto(archivo: str, dockerignore: str) -> bool:
    """Aplica las reglas de .dockerignore a un archivo de la raíz."""
    incluido = True
    for linea in dockerignore.splitlines():
        patron = linea.strip()
        if not patron or patron.startswith("#"):
            continue
        excepcion = patron.startswith("!")
        if fnmatchcase(archivo, patron[1:] if excepcion else patron):
            incluido = excepcion
    return incluido


def base_fija(ins: list[tuple[str, str]]) -> tuple[bool, str]:
    bases = [resto.split()[0] for nombre, resto in ins if nombre == "FROM" and resto]
    if not bases:
        return False, "falta FROM"
    base = bases[0]
    nombre = base.rsplit("/", 1)[-1]
    etiqueta = nombre.rpartition(":")[2]
    fija = "@sha256:" in base or bool(etiqueta and etiqueta.lower() != "latest")
    return fija, f"imagen base {base}" if fija else f"{base} no fija una versión"


def dependencias_antes(ins: list[tuple[str, str]], contexto: Path = RAIZ) -> tuple[bool, str]:
    copias_requisitos = [i for i, (nombre, resto) in enumerate(ins)
                         if nombre == "COPY" and "requirements" in resto]
    instalaciones = [i for i, (nombre, resto) in enumerate(ins)
                     if nombre == "RUN" and "pip install" in resto]
    copias_codigo = [i for i, (nombre, resto) in enumerate(ins)
                     if nombre == "COPY" and "requirements" not in resto]
    if not copias_requisitos or not instalaciones or not copias_codigo:
        return False, "faltan la copia de requisitos, pip install o la copia del código"
    if not max(copias_requisitos) < min(instalaciones) < min(copias_codigo):
        return False, "el código se copia antes de instalar las librerías"
    if any(nombre == "COPY" and resto.split()[:1] == ["."] for nombre, resto in ins):
        return False, "COPY . . incluye archivos que el servicio no necesita"
    dockerignore = leer(contexto / ".dockerignore")
    for posicion in copias_requisitos:
        archivo = ins[posicion][1].split()[0]
        if not (contexto / archivo).is_file():
            return False, f"{archivo} no existe para COPY"
        if dockerignore is not None and not incluido_en_contexto(archivo, dockerignore):
            return False, f".dockerignore excluye {archivo} del contexto"
    return True, "requisitos, instalación y después el código"


def escucha_afuera(ins: list[tuple[str, str]]) -> tuple[bool, str]:
    ok = any(nombre in ("CMD", "ENTRYPOINT") and "0.0.0.0" in resto
             for nombre, resto in ins)
    return ok, "el comando escucha en 0.0.0.0" if ok else "falta --host 0.0.0.0"


def usuario_comun(ins: list[tuple[str, str]]) -> tuple[bool, str]:
    usuarios = [resto.split()[0] for nombre, resto in ins if nombre == "USER" and resto]
    if not usuarios:
        return False, "falta USER: el servicio corre como root"
    usuario = usuarios[-1]
    return usuario not in ("root", "0"), f"último USER: {usuario}"


def sin_secretos(ins: list[tuple[str, str]]) -> tuple[bool, str]:
    sospechosas = []
    for nombre, resto in ins:
        if nombre == "ARG":
            claves = [resto.split("=", 1)[0].split()[0]] if resto else []
        elif nombre == "ENV":
            claves = re.findall(r"(?:^|\s)([A-Za-z_][A-Za-z_0-9]*)=", resto)
            if not claves and resto:
                claves = [resto.split()[0]]
        else:
            continue
        sospechosas.extend(clave for clave in claves if SECRETOS.search(clave))
    if sospechosas:
        return False, f"variables sospechosas: {sospechosas}"
    return True, "ningún ENV ni ARG con nombre de secreto"


def ignora_lo_sensible(_: list[tuple[str, str]], contexto: Path = RAIZ) -> tuple[bool, str]:
    texto = leer(contexto / ".dockerignore")
    if texto is None:
        return False, "falta .dockerignore"
    lineas = [linea.strip() for linea in texto.splitlines()
              if linea.strip() and not linea.lstrip().startswith("#")]
    faltan = [nombre for nombre in IGNORAR_MINIMO if nombre not in lineas]
    reingresan = [nombre for nombre in IGNORAR_MINIMO if f"!{nombre}" in lineas]
    if faltan or reingresan:
        return False, f"sin exclusión segura: {sorted(set(faltan + reingresan))}"
    return True, "excluye .env, .git y .venv"


def con_salud(ins: list[tuple[str, str]]) -> tuple[bool, str]:
    ok = any(nombre == "HEALTHCHECK" and "/salud" in resto
             for nombre, resto in ins)
    return ok, "HEALTHCHECK consulta /salud" if ok else "falta HEALTHCHECK para /salud"


COMPROBACIONES = [
    ("DF-1", "imagen base con versión fija", base_fija),
    ("DF-2", "dependencias antes del código", dependencias_antes),
    ("DF-3", "el servicio escucha hacia afuera", escucha_afuera),
    ("DF-4", "usuario sin privilegios", usuario_comun),
    ("DF-5", "sin secretos en ENV ni ARG", sin_secretos),
    ("DF-6", ".dockerignore con lo sensible", ignora_lo_sensible),
    ("DF-7", "comprobación de salud", con_salud),
]


def ejecutar(ruta: Path) -> bool:
    texto = leer(ruta)
    if texto is None:
        print(f"No encontré {ruta}.")
        return False
    ins = instrucciones(texto)
    cumplidas = 0
    for codigo, descripcion, prueba in COMPROBACIONES:
        if codigo in {"DF-2", "DF-6"}:
            ok, detalle = prueba(ins, ruta.resolve().parent)
        else:
            ok, detalle = prueba(ins)
        print(f"{'PASA ' if ok else 'FALLA'} {codigo} {descripcion} -> {detalle}")
        cumplidas += int(ok)
    print(f"\n{cumplidas} de {len(COMPROBACIONES)} reglas cumplidas")
    return cumplidas == len(COMPROBACIONES)


if __name__ == "__main__":
    archivo = Path(sys.argv[1]) if len(sys.argv) > 1 else RAIZ / "Dockerfile"
    sys.exit(0 if ejecutar(archivo) else 1)
