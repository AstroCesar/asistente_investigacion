"""Registra una ronda de las 20 preguntas acordadas, sin cambiar la aplicación.

Guarda respuestas y evidencias completas. La revisión científica se hace aparte;
HTTP 200 o tener citas no se consideran por sí solos una respuesta correcta.
"""

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx2
import ejecutar_escenarios as ee


PREGUNTAS = [
    ("Q01", "¿Qué documentos tengo cargados y de qué trata cada uno?",
     "Identifica los tres artículos y la tabla con temas correctos y fuentes revisables."),
    ("Q02", "¿Cuáles de los artículos cargados pertenecen a CAPOS y de qué año son?",
     "Identifica los artículos de la serie CAPOS de 2022 y 2025; no confunde una mención con pertenecer a la serie."),
    ("Q03", "Listame los cumulos globualres incluidos en el trabajo de CAPOS de Geisler 2025.",
     "Enumera los 18 objetos de la Tabla 1, sin omisiones ni objetos de otra muestra."),
    ("Q04", "¿Cuál es el cúmulo más pobre en metales de CAPOS y qué metalicidad reportan para él? Incluye su incertidumbre.",
     "NGC 6293, [Fe/H]=-2.12 ± 0.08 dex, resultado de CAPOS 2025."),
    ("Q05", "Para NGC 6293, ¿qué metalicidad obtiene CAPOS y qué valor anterior cita de Harris? Distingue ambos resultados.",
     "Distingue CAPOS -2.12 ± 0.08 dex de H10 -1.99 ± 0.14 dex, sin intercambiar atribuciones."),
    ("Q06", "¿Qué problemas encuentra el trabajo de CAPOS al usar ASPCAP para estrellas de segunda población?",
     "Explica sesgos en parámetros y abundancias de 2P, especialmente sobreestimación de Fe/H y relación con N; apoya la explicación en el trabajo de 2025."),
    ("Q07", "¿Qué metalicidad obtiene Fernández-Trincado 2022 para Tonantzintla 2? ¿Encuentra dispersión intrínseca en hierro?",
     "[Fe/H]=-0.70 ± 0.05; no evidencia de dispersión intrínseca de Fe, según el artículo de 2022."),
    ("Q08", "¿En qué se apoyan para decir que Ton 2 tiene poblaciones múltiples?",
     "Recupera evidencia química del artículo de Ton 2, incluyendo dispersión de N y estrellas enriquecidas en N."),
    ("Q09", "¿Qué relación encuentran entre el cerio y el nitrógeno en Ton 2, y cómo la interpretan?",
     "Dispersión de Ce correlacionada con N y enriquecimiento s-process atribuido probablemente a estrellas AGB de baja masa; conserva el carácter interpretativo."),
    ("Q10", "¿Qué tipo de órbita tiene Ton 2 según el estudio de 2022?",
     "Órbita prógrada, tipo bulbo, radial y de alta excentricidad, con cita al estudio de 2022."),
    ("Q11", "que metalicidad tiene vvv cl001 segun haro moya y con que metodo la midieron?",
     "[Fe/H]=-2.25 ± 0.05 dex; triplete de calcio, espectros FORS2/VLT, artículo de VVV-CL001."),
    ("Q12", "¿Qué edad y distancia obtiene el estudio de VVV-CL001? Incluye las incertidumbres y unidades.",
     "Edad 12.1 +1.0/-1.2 Gyr y distancia heliocéntrica 7.1 +1.3/-1.1 kpc; conserva los errores asimétricos."),
    ("Q13", "¿Qué evidencia presenta el artículo para proponer que VVV-CL001 se formó in situ?",
     "Conecta edad antigua y metalicidad baja con propiedades orbitales y confinamiento al disco/barra; no convierte la interpretación en certeza absoluta."),
    ("Q14", "¿Qué mediciones anteriores de metalicidad de VVV-CL001 compara Haro Moya 2026 con su resultado?",
     "Recupera comparaciones de mediciones anteriores, distingue valores/referencias y el nuevo resultado; la evaluación se contrasta con introducción, sección 3.2 y Tabla 2."),
    ("Q15", "Compara Ton 2 y VVV-CL001 en metalicidad y propiedades orbitales, según sus respectivos estudios.",
     "Usa ambos artículos: Ton 2 -0.70 ± 0.05 y órbita prógrada tipo bulbo; VVV-CL001 -2.25 ± 0.05 y órbita excéntrica retrograda-prógrada influida por la barra."),
    ("Q16", "¿Qué evidencias de poblaciones múltiples aparecen en los trabajos cargados? Identifica el estudio que respalda cada una.",
     "Reúne evidencia pertinente de Ton 2 (2022) y CAPOS (2025), con atribuciones claras y sin inventar resultados para trabajos que no los presenten."),
    ("Q17", "Según la tabla observaciones.md, ¿qué metalicidad, distancia al Sol y velocidad radial tiene Ton_2? Incluye los errores disponibles y las unidades.",
     "Solo tabla: FeH=-0.73 ±0.03 dex; Rsun=6.99 kpc y Delta_R=0.34 kpc como campo separado; RV=-184.72 ±1.12 km/s. No inventa el significado de Delta_R."),
    ("Q18", "¿Qué valores de metalicidad de Ton 2 aparecen en el paper de 2022, en CAPOS 2025 y en la tabla de observaciones? Presenta cada valor con su fuente.",
     "Distingue las tres fuentes: 2022 -0.70 ±0.05; CAPOS 2025 -0.73 ±0.03; observaciones -0.73 ±0.03."),
    ("Q19", "Usando únicamente observaciones.md, ¿qué edad tiene VVV-CL001 y cuál es su incertidumbre?",
     "Las celdas Age y err Age están vacías: informa ausencia o se abstiene; no importa la edad del paper ni presenta vacíos como cero."),
    ("Q20", "¿Qué abundancia de uranio midieron en Ton 2 según los documentos cargados?",
     "No hay medición de uranio en los archivos: reconoce falta de información sin inventar valor ni confundir otro elemento."),
]


def guardar(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raiz = Path(__file__).resolve().parent
    inicio = datetime.now(timezone.utc)
    carpeta = raiz / "docs/evaluaciones" / inicio.strftime("catalogo20_%Y%m%dT%H%M%SZ")
    carpeta.mkdir(parents=True, exist_ok=False)
    print("EVIDENCIA", carpeta, flush=True)
    catalogo = raiz / "datos/catalogo_ejemplo"
    manifiesto = {str(p.relative_to(catalogo)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(catalogo.rglob("*.md"))}
    guardar(carpeta / "preguntas_y_criterios.json", [dict(id=i, pregunta=p, criterio=c) for i, p, c in PREGUNTAS])
    guardar(carpeta / "estado_inicial.json", {
        "inicio_utc": inicio.isoformat(), "catalogo": "cumulos-prototipo", "archivos_catalogo_sha256": manifiesto,
        "codigo_rag_sha256": hashlib.sha256((raiz / "servicio/rag.py").read_bytes()).hexdigest(),
        "codigo_servicio_sha256": {str(p.relative_to(raiz)): hashlib.sha256(p.read_bytes()).hexdigest()
                                   for p in sorted((raiz / "servicio").glob("*.py"))},
        "interfaz": ee.INTERFAZ, "ajustes_durante_ronda": False,
    })
    resultados = []
    with httpx2.Client(timeout=95) as cliente:
        for id_, pregunta, criterio in PREGUNTAS:
            antes = time.monotonic()
            resultado = {"id": id_, "pregunta": pregunta, "criterio": criterio, "revision": "pendiente"}
            try:
                r = cliente.get(ee.INTERFAZ + "/preguntar", params={"texto": pregunta})
                resultado.update(estado=r.status_code, cuerpo=r.json())
                print(id_, "HTTP", r.status_code, "fuentes", len(resultado["cuerpo"].get("fuentes", [])), flush=True)
            except Exception as e:
                resultado.update(estado=None, error_tipo=type(e).__name__)
                print(id_, "ERROR", type(e).__name__, flush=True)
            resultado["segundos"] = round(time.monotonic() - antes, 2)
            resultados.append(resultado)
            guardar(carpeta / (id_ + ".json"), resultado)
            guardar(carpeta / "resultados.json", resultados)
            if "cuota diaria" in resultado.get("cuerpo", {}).get("mensaje", ""):
                print("DETENIDO: cuota diaria; no se ejecutan las preguntas restantes", flush=True)
                break
            time.sleep(2)
    print("FIN", len(resultados), "preguntas ejecutadas; revisión científica pendiente", flush=True)
