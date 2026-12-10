"""Trazas locales por consulta; no cambian el registro de ejecución del curso."""

import argparse
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
import logging
import os
from pathlib import Path
import re
import tempfile
import time
from uuid import uuid4


_actual = ContextVar("traza_consulta", default=None)
logger = logging.getLogger("servicio")


def directorio():
    return Path(os.getenv("TRAZAS_DIRECTORIO", str(Path(os.getenv("RAG_DIRECTORIO", "datos_rag")) / "trazas")))


def _convertir(valor):
    if isinstance(valor, (set, frozenset)):
        return sorted(valor)
    if hasattr(valor, "model_dump"):
        return valor.model_dump()
    raise TypeError("Tipo no admitido en una traza")


@lru_cache(maxsize=1)
def codigo():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(Path(__file__).parent.glob("*.py"))}


def anotar(etapa, datos):
    traza = _actual.get()
    if traza is None:
        return
    try:
        # Una etapa conserva su estado aunque el código modifique después los candidatos.
        copia = json.loads(json.dumps(datos, ensure_ascii=False, default=_convertir))
        traza["etapas"].append({"etapa": etapa, "datos": copia})
    except (TypeError, ValueError):
        traza["captura_incompleta"] = True
        logger.warning("No se pudo capturar una etapa de la consulta %s", traza["id"])


def _guardar(traza):
    carpeta = directorio()
    carpeta.mkdir(parents=True, exist_ok=True)
    nombre = f"rag-traza-{traza['fecha_utc_archivo']}-{traza['id']}.json"
    temporal = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=carpeta, suffix=".part", delete=False) as f:
            temporal = Path(f.name)
            json.dump(traza, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(temporal, carpeta / nombre)
    finally:
        if temporal is not None and temporal.exists():
            temporal.unlink()


@contextmanager
def consulta(pregunta):
    if os.getenv("TRAZAS_HABILITADAS", "0") != "1":
        yield None
        return
    fecha = datetime.now(timezone.utc)
    traza = {"version": "traza-consulta-v1", "id": uuid4().hex,
             "fecha_utc": fecha.isoformat(), "fecha_utc_archivo": fecha.strftime("%Y%m%dT%H%M%S.%fZ"),
             # La traza guarda lo que sirve para depurar sin el texto: la
             # longitud. RNF-01 y CA-08 de mi ficha lo piden, y compose.yaml
             # enciende las trazas en el contenedor, asi que aqui se escribiria
             # en disco la pregunta de una persona real.
             "pregunta_longitud": len(pregunta),
             "catalogo": os.getenv("RAG_CATALOGO", "ensayo"),
             "codigo_sha256": codigo(), "etapas": [], "captura_incompleta": False}
    token = _actual.set(traza)
    inicio = time.monotonic()
    try:
        yield traza
    except Exception as error:
        # No se guardan mensajes del SDK, cabeceras, clientes ni variables de entorno.
        traza.update(estado="error", error={"tipo": type(error).__name__,
                                          "causa": type(error.__cause__).__name__ if error.__cause__ else None})
        raise
    else:
        traza["estado"] = "completada"
    finally:
        traza["duracion_ms"] = round((time.monotonic() - inicio) * 1000)
        try:
            _guardar(traza)
        except OSError:
            logger.warning("No se pudo guardar la traza de la consulta %s", traza["id"])
        finally:
            _actual.reset(token)


def resumir(traza):
    etapas = {e["etapa"]: e["datos"] for e in traza["etapas"]}
    contexto = etapas.get("entrada_modelo", {}).get("fragmentos", [])
    return {k: traza.get(k) for k in ("id", "fecha_utc", "catalogo", "pregunta_longitud", "estado", "duracion_ms", "captura_incompleta", "error")} | {
        "etapas": [e["etapa"] for e in traza["etapas"]],
        "plan": etapas.get("plan"), "pasajes_modelo": len(contexto),
        "fuentes_modelo": sorted({f["fuente"] for f in contexto}),
        "respuesta_api": etapas.get("respuesta_api"),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo", default=os.getenv("RAG_CATALOGO", "ensayo"))
    parser.add_argument("--id")
    parser.add_argument("--completa", action="store_true")
    args = parser.parse_args(argv)
    if args.id and not re.fullmatch(r"[0-9a-f]{32}", args.id):
        parser.error("El identificador debe tener 32 caracteres hexadecimales.")
    for ruta in sorted(directorio().glob("rag-traza-*.json"), reverse=True):
        if args.id and not ruta.name.endswith("-" + args.id + ".json"):
            continue
        traza = json.loads(ruta.read_text(encoding="utf-8"))
        if traza["catalogo"] == args.catalogo:
            print(json.dumps(traza if args.completa else resumir(traza), ensure_ascii=False, indent=2))
            return 0
    print(json.dumps({"estado": "sin_trazas", "catalogo": args.catalogo}))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
