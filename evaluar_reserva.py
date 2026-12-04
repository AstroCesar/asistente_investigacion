"""Ejecuta las preguntas independientes después de fijar la búsqueda."""

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx2
import ejecutar_escenarios as ee


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raiz = Path(__file__).resolve().parent
    entrada = raiz / "docs/evaluaciones/reserva6_20261204.json"
    preguntas = json.loads(entrada.read_text(encoding="utf-8"))["preguntas"]
    carpeta = raiz / "docs/evaluaciones" / datetime.now(timezone.utc).strftime("reserva6_%Y%m%dT%H%M%SZ")
    carpeta.mkdir(parents=True, exist_ok=False)
    (carpeta / "preguntas_y_criterios.json").write_bytes(entrada.read_bytes())
    codigo = {str(p.relative_to(raiz)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((raiz / "servicio").glob("*.py"))}
    (carpeta / "codigo_inicial.json").write_text(json.dumps(codigo, indent=2), encoding="utf-8")
    print("EVIDENCIA", carpeta, flush=True)
    resultados = []
    with httpx2.Client(timeout=95) as cliente:
        for caso in preguntas:
            inicio = time.monotonic()
            resultado = {**caso, "revision": "pendiente"}
            try:
                r = cliente.get(ee.INTERFAZ + "/preguntar", params={"texto": caso["pregunta"]})
                resultado.update(estado=r.status_code, cuerpo=r.json())
                print(caso["id"], "HTTP", r.status_code, flush=True)
            except Exception as error:
                resultado.update(estado=None, error_tipo=type(error).__name__)
                print(caso["id"], type(error).__name__, flush=True)
            resultado["segundos"] = round(time.monotonic() - inicio, 2)
            resultados.append(resultado)
            (carpeta / (caso["id"] + ".json")).write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
            (carpeta / "resultados.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")
            if "cuota diaria" in resultado.get("cuerpo", {}).get("mensaje", ""):
                break
            time.sleep(2)
    actual = {str(p.relative_to(raiz)): hashlib.sha256(p.read_bytes()).hexdigest()
              for p in sorted((raiz / "servicio").glob("*.py"))}
    print("FIN", len(resultados), "preguntas; código sin cambios:", actual == codigo, flush=True)
