"""Generación de la respuesta, independiente de la búsqueda y los embeddings."""

import json

from servicio import trazas


def configuracion(tipos, instruccion):
    """El mismo contrato de salida para cada modelo que se compare."""
    return tipos.GenerateContentConfig(
        system_instruction=instruccion, temperature=0,
        response_mime_type="application/json",
        response_schema={
            "type": "OBJECT", "required": ["respuesta", "evidencias", "casos", "aclaracion", "responde_pregunta"],
            "properties": {
                "respuesta": {"type": "STRING"},
                "responde_pregunta": {"type": "BOOLEAN"},
                "aclaracion": {"type": "STRING"},
                "evidencias": {"type": "ARRAY", "items": {
                    "type": "OBJECT", "required": ["fragmento"],
                    "properties": {"fragmento": {"type": "INTEGER"}},
                }},
                "casos": {"type": "ARRAY", "items": {
                    "type": "OBJECT", "required": ["caso", "observacion", "alcance", "limites", "evidencias"],
                    "properties": {
                        **{k: {"type": "STRING"} for k in ("caso", "observacion", "alcance", "limites")},
                        "evidencias": {"type": "ARRAY", "items": {
                            "type": "OBJECT", "required": ["fragmento"],
                            "properties": {"fragmento": {"type": "INTEGER"}},
                        }},
                    },
                }},
            },
        },
    )


def generar(cliente, tipos, *, modelo, pregunta, fragmentos, instruccion, revision=None):
    """Una llamada; devuelve la respuesta del SDK para validarla en el servicio."""
    datos = {"pregunta": pregunta, "fragmentos": fragmentos}
    if revision is not None:
        datos["revision_evidencia"] = revision
    opciones = configuracion(tipos, instruccion)
    trazas.anotar("entrada_modelo", {
        **datos, "modelo": modelo, "instruccion": instruccion,
        "parametros": opciones.model_dump(mode="json", exclude_none=True),
    })
    respuesta = cliente.models.generate_content(
        model=modelo, contents=json.dumps(datos, ensure_ascii=False), config=opciones,
    )
    trazas.anotar("salida_modelo", {"texto": respuesta.text})
    return respuesta
