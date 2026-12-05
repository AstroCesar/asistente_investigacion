"""Prepara una copia verificada de los archivos del reranker; no modifica el índice."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import urllib.request
import zipfile


MODELO = "ms-marco-MultiBERT-L-12"
REVISION = "4ff30d6163a07ff49500df0cb461bcace1394493"
URL = f"https://huggingface.co/prithivida/flashrank/resolve/{REVISION}/{MODELO}.zip"
SHA256 = "2c8ae5542f1538e355e9f295d349fc030b5cf7d398c8728c362f0e5129776971"


def preparar(destino):
    destino = Path(destino).resolve()
    destino.mkdir(parents=True, exist_ok=True)
    archivo = destino / (MODELO + ".zip")
    if not archivo.exists():
        temporal = archivo.with_suffix(".zip.part")
        with urllib.request.urlopen(URL, timeout=60) as respuesta, temporal.open("wb") as salida:
            while bloque := respuesta.read(1024 * 1024):
                salida.write(bloque)
        if hashlib.sha256(temporal.read_bytes()).hexdigest() != SHA256:
            raise ValueError("La huella del modelo no coincide con la publicada.")
        os.replace(temporal, archivo)
    if hashlib.sha256(archivo.read_bytes()).hexdigest() != SHA256:
        raise ValueError("La copia local del modelo tiene una huella diferente.")
    with zipfile.ZipFile(archivo) as comprimido:
        for entrada in comprimido.infolist():
            if not (destino / entrada.filename).resolve().is_relative_to(destino):
                raise ValueError("El archivo contiene una ruta fuera de su carpeta.")
        comprimido.extractall(destino)
    origen = {"modelo": MODELO, "fuente": URL, "revision": REVISION, "sha256_zip": SHA256,
              "autor_distribucion": "Prithivi Da / prithivida", "licencia_modelos": "CC-BY-SA-4.0 según el repositorio del autor"}
    (destino / "origen_modelo.json").write_text(json.dumps(origen, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return origen


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, required=True)
    print(json.dumps(preparar(parser.parse_args().destino), ensure_ascii=False, indent=2))
