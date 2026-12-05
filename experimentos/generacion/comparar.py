"""Compara solo la generación sobre entradas de trazas ya guardadas."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import time

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ))

from servicio import config, generacion
from servicio.rag import INSTRUCCION, SalidaModelo, presentar_respuesta


def huella(datos):
    return hashlib.sha256(json.dumps(datos, ensure_ascii=False, sort_keys=True).encode()).hexdigest()


def entrada_traza(ruta):
    traza = json.loads(Path(ruta).read_text(encoding="utf-8-sig"))
    entradas = [e["datos"] for e in traza["etapas"] if e["etapa"] == "entrada_modelo"]
    if len(entradas) != 1 or traza.get("captura_incompleta"):
        raise ValueError("Se necesita una traza completa con una sola entrada al modelo")
    entrada = entradas[0]
    if entrada["instruccion"] != INSTRUCCION:
        raise ValueError("Las instrucciones guardadas no coinciden con el código actual")
    # Estos pasajes ya son la entrada exacta del modelo: no se recuperan ni comprimen otra vez.
    datos = {k: entrada[k] for k in ("pregunta", "fragmentos", "instruccion")}
    return traza, datos


def validar_salida(texto, fragmentos):
    salida = SalidaModelo.model_validate_json(texto or "{}")
    citas = [*salida.evidencias, *(e for c in salida.casos for e in c.evidencias)]
    if any(e.fragmento > len(fragmentos) for e in citas):
        raise ValueError("La respuesta cita un fragmento que no recibió")
    if any(not c.evidencias for c in salida.casos):
        raise ValueError("Hay un caso sin evidencia")
    return presentar_respuesta(salida, fragmentos)


def guardar(ruta, informe):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".part")
    temporal.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporal, ruta)


def comparar(cliente, tipos, casos, modelos, repeticiones, salida):
    informe = {
        "fecha_utc": datetime.now(timezone.utc).isoformat(),
        "alcance": "Solo generación; sin búsqueda, embeddings, carga ni acceso al índice.",
        "codigo_sha256": {p: hashlib.sha256((RAIZ / p).read_bytes()).hexdigest()
                          for p in ("servicio/generacion.py", "servicio/rag.py", "experimentos/generacion/comparar.py")},
        "modelos": modelos, "repeticiones": repeticiones, "casos": [], "resultados": [],
    }
    for caso in casos:
        traza, datos = entrada_traza(caso["traza"])
        opciones = generacion.configuracion(tipos, datos["instruccion"]).model_dump(mode="json", exclude_none=True)
        identidad = huella({**datos, "parametros": opciones})
        informe["casos"].append({"id": caso["id"], "traza_id": traza["id"],
            "traza_sha256": hashlib.sha256(Path(caso["traza"]).read_bytes()).hexdigest(),
            "entrada_sha256": identidad, "pregunta": datos["pregunta"],
            "pasajes": len(datos["fragmentos"]), "parametros": opciones})
        for vuelta in range(repeticiones):
            # Alterna el orden en repeticiones para no favorecer siempre al primero.
            for modelo in modelos[::1 if vuelta % 2 == 0 else -1]:
                resultado = {"caso": caso["id"], "modelo_solicitado": modelo,
                             "repeticion": vuelta + 1, "entrada_sha256": identidad}
                inicio = time.monotonic()
                try:
                    respuesta = generacion.generar(cliente, tipos, modelo=modelo, **datos)
                    resultado.update(texto_modelo=respuesta.text,
                                     modelo_devuelto=getattr(respuesta, "model_version", None))
                    uso = getattr(respuesta, "usage_metadata", None)
                    resultado["uso"] = uso.model_dump(mode="json", exclude_none=True) if uso else {}
                    resultado["respuesta_api"] = validar_salida(respuesta.text, datos["fragmentos"])
                    resultado["estado"] = "estructura_valida"  # No equivale a corrección científica.
                except Exception as error:
                    resultado.update(estado="error", error={"tipo": type(error).__name__,
                        "codigo": getattr(error, "code", None)})
                resultado["duracion_ms"] = round((time.monotonic() - inicio) * 1000)
                informe["resultados"].append(resultado)
                guardar(salida, informe)
                print(json.dumps({k: resultado[k] for k in
                    ("caso", "modelo_solicitado", "repeticion", "estado", "duracion_ms")}), flush=True)
    return informe


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entradas", type=Path, required=True)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--modelos", nargs=2, default=["gemini-3.5-flash-lite", "gemini-3.8-flash"])
    parser.add_argument("--repeticiones", type=int, choices=[1, 2], default=1)
    parser.add_argument("--solo", choices=["casos_y_limites", "dato_y_metodo"])
    parser.add_argument("--solo-acceso", action="store_true")
    args = parser.parse_args(argv)
    if args.modelos[0] == args.modelos[1]:
        parser.error("Se necesitan dos modelos diferentes")
    from dotenv import load_dotenv
    from google import genai
    from google.genai import types

    load_dotenv(RAIZ / ".env", override=False)
    casos = [{"id": "casos_y_limites", "traza": args.entradas / "traza_problema.json"},
             {"id": "dato_y_metodo", "traza": args.entradas / "traza_control.json"}]
    casos = [c for c in casos if not args.solo or c["id"] == args.solo]
    # Valida antes de gastar llamadas. La clave solo llega al cliente, nunca al informe.
    for caso in casos:
        entrada_traza(caso["traza"])
    cliente = genai.Client(api_key=config.clave_modelo(), http_options=types.HttpOptions(
        timeout=60000, retry_options=types.HttpRetryOptions(attempts=1)))
    try:
        acceso = []
        for modelo in args.modelos:
            try:
                ficha = cliente.models.get(model=modelo)
                acceso.append({"modelo": modelo, "estado": "disponible", "nombre": ficha.name,
                               "acciones": ficha.supported_actions})
            except Exception as error:
                acceso.append({"modelo": modelo, "estado": "error", "tipo": type(error).__name__,
                               "codigo": getattr(error, "code", None)})
        guardar(args.salida.with_name(args.salida.stem + "_acceso.json"), acceso)
        print(json.dumps(acceso, ensure_ascii=False), flush=True)
        if args.solo_acceso or any(a["estado"] != "disponible" for a in acceso):
            return int(any(a["estado"] != "disponible" for a in acceso))
        informe = comparar(cliente, types, casos, args.modelos, args.repeticiones, args.salida)
        return int(any(r["estado"] == "error" for r in informe["resultados"]))
    finally:
        cliente.close()


if __name__ == "__main__":
    raise SystemExit(main())
