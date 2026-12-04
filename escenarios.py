"""Preguntas y expectativas escritas antes de medir el recorrido completo.

Los casos que hoy fallen conservan la expectativa del producto: no se cambian
a una abstención solo para dejar la tabla en verde.
"""

SIN_CONTEXTO = "No tengo información suficiente y verificada para responder esto."

ESCENARIOS = [
    {
        "id": "E-01", "categoria": "frecuente", "descripcion": "intervalo de tomas",
        "pregunta": "¿Cada cuánto se planifican las tomas?", "estado": 200,
        "contiene": ["10 minutos"], "fuentes": ["plan_transito.txt"],
    },
    {
        "id": "E-02", "categoria": "frecuente", "descripcion": "filtro de la toma A2",
        "pregunta": "¿Qué filtro figura en la toma A2?", "estado": 200,
        "contiene": ["rojo"], "fuentes": ["registro_sesion.md"],
    },
    {
        "id": "E-03", "categoria": "variante", "descripcion": "misma pregunta en mayúsculas",
        "pregunta": "¿CADA CUÁNTO SE PLANIFICAN LAS TOMAS?", "estado": 200,
        "contiene": ["10 minutos"], "fuentes": ["plan_transito.txt"],
    },
    {
        "id": "E-04", "categoria": "variante", "descripcion": "espacios alrededor de la pregunta",
        "pregunta": "  ¿Qué filtro figura en la toma A2?  ", "estado": 200,
        "contiene": ["rojo"], "fuentes": ["registro_sesion.md"],
    },
    {
        "id": "E-05", "categoria": "variante", "descripcion": "intervalo sin tilde",
        "pregunta": "¿Cada cuanto se planifican las tomas?", "estado": 200,
        "contiene": ["10 minutos"], "fuentes": ["plan_transito.txt"],
    },
    {
        "id": "E-06", "categoria": "variante", "descripcion": "filtro con otra redacción",
        "pregunta": "¿Qué filtro se usó en la toma A2?", "estado": 200,
        "contiene": ["rojo"], "fuentes": ["registro_sesion.md"],
    },
    {
        "id": "E-07", "categoria": "compuesta", "descripcion": "intervalo y filtro en una pregunta",
        "pregunta": "¿Cada cuánto se planifican las tomas y qué filtro figura en la toma A2?",
        "estado": 200, "contiene": ["10 minutos", "rojo"],
        "fuentes": ["plan_transito.txt", "registro_sesion.md"],
    },
    {
        "id": "E-08", "categoria": "fuera de alcance", "descripcion": "pregunta sobre el Sol",
        "pregunta": "¿Por qué brilla el Sol?", "estado": 200,
        "contiene": [SIN_CONTEXTO], "fuentes": [],
    },
    {
        "id": "E-09", "categoria": "fuera de alcance", "descripcion": "masa de Júpiter",
        "pregunta": "¿Cuál es la masa de Júpiter?", "estado": 200,
        "contiene": [SIN_CONTEXTO], "fuentes": [],
    },
    {
        "id": "E-10", "categoria": "sin mezcla", "descripcion": "filtro sin arrastrar el intervalo",
        "pregunta": "¿Qué filtro figura en la toma A2?", "estado": 200,
        "contiene": ["rojo"], "no_contiene": ["10 minutos"],
        "fuentes": ["registro_sesion.md"],
    },
    {
        "id": "E-11", "categoria": "error esperado", "descripcion": "pregunta vacía",
        "pregunta": "", "estado": 422, "contiene": [],
        "codigo": "entrada_invalida", "campo": "pregunta",
    },
    {
        "id": "E-12", "categoria": "error esperado", "descripcion": "pregunta de 600 caracteres",
        "pregunta": "a" * 600, "estado": 422, "contiene": [],
        "codigo": "entrada_invalida", "campo": "pregunta",
    },
    {
        "id": "E-13", "categoria": "control", "descripcion": "hora de A2 no informada",
        "pregunta": "¿A qué hora se hizo la toma A2?", "estado": 200,
        "contiene": [SIN_CONTEXTO], "fuentes": [],
    },
    {
        "id": "E-14", "categoria": "control", "descripcion": "intervalo con otra redacción",
        "pregunta": "¿Cada cuántos minutos se hacen las tomas?", "estado": 200,
        "contiene": ["10 minutos"], "fuentes": ["plan_transito.txt"],
    },
]
