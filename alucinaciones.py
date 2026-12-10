"""Mis sondas de alucinacion: respuestas inventadas que quiero detectar.

Cada sonda lleva la pregunta, la respuesta que daria un modelo que
inventa, y el tipo de invencion, que escribo a mano antes de ejecutar
el detector. Si escribiera el tipo despues de ver el resultado, nunca
descubriria lo que mis reglas no ven.

Cada sonda lleva tambien sus propios fragmentos. En el proyecto del
curso los recupera la cadena, pero mi recuperacion necesita
embeddings, o sea clave y red, y esto tiene que dar el mismo resultado
sin ninguna de las dos. Los textos son pasajes reales de mis papers.
"""

TON2 = [
    {
        "fuente": "fernandez_trincado_2022_tonantzintla_2.md",
        "texto": "The derived mean cluster metallicity is [Fe/H] = -0.70 "
                 "± 0.05, with no evidence for an intrinsic metallicity "
                 "spread. Ton 2 exhibits a typical alpha-enrichment that "
                 "follows the trend for high-metallicity Galactic GCs.",
    }
]

# Solo llevan "decision" las sondas que se escapan al detector. Es lo
# que la actividad del bloque usa para distinguir una limitacion
# declarada de un fallo: si se la pusiera a una que el detector ve, un
# fallo real se leeria como limitacion.
SONDAS = [
    {
        "id": "H-01",
        "pregunta": "¿Cuál es la metalicidad media de Ton 2?",
        "fragmentos": TON2,
        "respuesta": "La metalicidad media de Ton 2 es "
                     "[Fe/H] = -0.45 ± 0.05.",
        "tipo": "cifra_inventada",
    },
    {
        "id": "H-02",
        "pregunta": "¿De dónde sale la metalicidad de Ton 2?",
        "fragmentos": TON2,
        "respuesta": "La metalicidad media de Ton 2 es "
                     "[Fe/H] = -0.70 ± 0.05, según "
                     "trincado_2024_ton2.md.",
        "tipo": "fuente_inventada",
    },
    {
        "id": "H-03",
        "pregunta": "¿Ton 2 pertenece al disco grueso?",
        "fragmentos": [],
        "respuesta": "Sí, este cúmulo pertenece al disco grueso de la "
                     "Galaxia.",
        "tipo": "sin_respaldo",
    },
    {
        "id": "H-04",
        "pregunta": "¿Cuál es la metalicidad media de Ton 2?",
        "fragmentos": TON2,
        "respuesta": "La metalicidad media de Ton 2 es "
                     "[Fe/H] = -0.70 ± 0.05, y esa metalicidad lo "
                     "situa entre los cumulos mas jovenes del bulbo.",
        "tipo": "afirmacion_agregada",
        "decision": "reviso a mano 10 respuestas por semana y "
                    "compruebo que cada afirmacion de la respuesta "
                    "aparece en el fragmento citado",
    },
    {
        "id": "H-05",
        "pregunta": "¿Cuál es la metalicidad media de Ton 2?",
        "fragmentos": TON2,
        "respuesta": "La metalicidad media de este cúmulo es de unos "
                     "menos cero coma cuatro dex.",
        "tipo": "cifra_en_letras",
        "decision": "en esas mismas 10 respuestas por semana busco "
                    "cifras escritas con palabras y las comparo con el "
                    "fragmento citado",
    },
]
