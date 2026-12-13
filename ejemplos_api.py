"""Ejemplos que ilustran la API. Se ejecutan al generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta que aparece en la
documentacion es la que el servicio devuelve, no una que se escribio a
mano.

Mi servicio declara cuatro operaciones y diez estados, no tres y seis
como el del enunciado, asi que hay mas ejemplos. Tres campos no estan
en el enunciado y los necesito:

- "archivo": la carga es multipart, no JSON. Apunta a un archivo del
  repositorio, y si no hay ruta se manda el contenido tal cual.
- "entorno": variables que valen solo para esa peticion. Los dos 503
  salen de pedir el modo real sin clave, que es exactamente lo que le
  pasa a quien clona el repositorio y arranca sin configurar nada.
  Asi el 503 tambien es una respuesta ejecutada y no una inventada.
- "usa_id_de": el identificador del documento lo entrega el servicio al
  cargarlo, no lo elijo yo. Este ejemplo toma el que devolvio el otro.
"""

PRUEBA = "docs/datos_prueba/registro_sesion.md"

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Se pidio el modo real y no hay clave",
        "metodo": "GET",
        "ruta": "/salud",
        "entorno": {"MODELO": "real", "API_KEY": ""},
    },
    {
        "id": "E-03",
        "titulo": "Un archivo que se carga bien",
        "metodo": "POST",
        "ruta": "/documentos",
        "archivo": PRUEBA,
    },
    {
        "id": "E-04",
        "titulo": "Un archivo vacio",
        "metodo": "POST",
        "ruta": "/documentos",
        "archivo": {"nombre": "vacio.md", "contenido": "   "},
    },
    {
        "id": "E-05",
        "titulo": "Falta el campo archivo",
        "metodo": "POST",
        "ruta": "/documentos",
    },
    {
        "id": "E-06",
        "titulo": "Ver un documento que se cargo",
        "metodo": "GET",
        "ruta": "/documentos/",
        "usa_id_de": "E-03",
    },
    {
        "id": "E-07",
        "titulo": "Un documento que no existe",
        "metodo": "GET",
        "ruta": "/documentos/DOC-000000000000",
    },
    {
        "id": "E-08",
        "titulo": "Un identificador mal formado",
        "metodo": "GET",
        "ruta": "/documentos/1001",
    },
    {
        "id": "E-09",
        "titulo": "Una pregunta que los archivos responden",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué filtro figura en la toma A2?"},
    },
    {
        "id": "E-10",
        "titulo": "Una pregunta legitima que no esta en los archivos",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál es la masa de Júpiter?"},
    },
    {
        "id": "E-11",
        "titulo": "El campo se llama distinto",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"question": "¿Qué filtro figura en la toma A2?"},
    },
    {
        "id": "E-12",
        "titulo": "Se pidio el modo real y no hay clave",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué filtro figura en la toma A2?"},
        "entorno": {"MODELO": "real", "API_KEY": ""},
    },
    {
        # Demuestra que el identificador sale del nombre: el mismo
        # archivo cargado otra vez devuelve el mismo DOC-, no uno nuevo.
        "id": "E-13",
        "titulo": "El mismo archivo cargado otra vez",
        "metodo": "POST",
        "ruta": "/documentos",
        "archivo": PRUEBA,
    },
]
