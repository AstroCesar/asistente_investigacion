"""Mi Matriz de Pruebas: diez escenarios sobre el asistente de investigacion.

Cada escenario declara la peticion, lo que se espera y que requisito o
criterio de la ficha cubre. Se ejecuta con ejecutar_matriz.py.

Lo esperado sale de docs/ficha_diseno_funcional.md o del contrato de los
esquemas, nunca de lo que responde el servicio. Las referencias son:

  CA-01  indice sin el dato -> 200 con el aviso de informacion insuficiente
         y "fuentes" vacia.
  CA-02  pregunta ausente o fuera del rango de 3 a 500 caracteres, contados
         despues de quitar los espacios de los extremos -> 422 que
         identifica el campo "pregunta".
  CA-04  TXT vacio en el campo multipart "archivo" -> 400, y la coleccion
         persistida conserva su cuenta anterior.
  CA-06  pregunta sobre un dato que el catalogo no trata -> aviso de
         informacion insuficiente y "fuentes" vacia.
  Esquemas: el identificador de documento cumple ^DOC-[0-9a-f]{12}$.

Las seis tecnicas del bloque, y donde se aplican:

  Limite y uno mas        MP-03 (501, primero rechazado), MP-04 (2, ultimo
                          rechazado) y MP-05 (3, primero aceptado).
  Ausencia                MP-02 (sin el campo), MP-06 (archivo sin
                          contenido) y MP-07 (solo espacios).
  Formato                 MP-08: hexadecimal en mayusculas, forma casi
                          correcta del identificador.
  Existe en forma, no en
  datos                   MP-09: identificador valido de un documento que
                          no esta en el indice.
  Representacion          MP-10: el mismo limite inferior escrito con
                          espacios alrededor, que la ficha manda quitar
                          antes de contar.
  Ambiguedad del lenguaje no se cubre aqui. Ver la nota de abajo.

No se incluye la pregunta de exactamente 500 caracteres porque la leccion
pide no repetir lo que ya cubria la matriz del caso modelo.

Lo que esta matriz no puede cubrir, y por que: la recuperacion de este
proyecto necesita embeddings, o sea clave y red, y la matriz tiene que dar
el mismo resultado sin ninguna de las dos. Con el indice vacio, una
pregunta con la tilde escrita como signo suelto y una con una palabra clave
usada en otro sentido terminan las dos en la misma abstencion, de modo que
no distinguirian un defecto de normalizacion ni uno de ambiguedad. Esos dos
casos estan medidos aparte, en la auditoria del catalogo, y se declaran como
limitacion en lugar de fingir que un escenario los protege.

Sobre RF-04: el volumen entre reinicios no se puede comprobar con la
aplicacion en memoria. Aqui se traza por CA-04, que habla de la coleccion
persistida, y por MP-09, que consulta el indice. Se ejercita de verdad de
dos maneras: ejecutando esta misma matriz contra los contenedores con
"--url http://127.0.0.1:8000", y con verificar_ejecucion.py del Bloque 41,
que levanta Docker y comprueba el volumen.
"""

MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "pregunta bien formada sobre un dato ajeno al catalogo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "¿Cuál es la masa de Júpiter?"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["suficiente y verificada"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "RF-03", "CA-06"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo pregunta",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-03", "CA-02"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "501 caracteres, uno sobre el limite de la ficha",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "a" * 501},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta", "500"]},
        "cubre": ["RF-03", "CA-02"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "dos caracteres, uno bajo el minimo de la ficha",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "ab"},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta", "3"]},
        "cubre": ["RF-03", "CA-02"],
    },
    {
        "id": "MP-05",
        "tipo": "borde",
        "escenario": "tres caracteres, el minimo que la ficha admite",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "abc"},
        },
        "esperado": {
            "estado": 200,
            "contiene": ["suficiente y verificada"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "RF-03", "CA-01"],
    },
    {
        "id": "MP-06",
        "tipo": "invalido",
        "escenario": "TXT vacio en el campo multipart archivo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/documentos",
            "archivo": ("vacio.txt", ""),
        },
        "esperado": {"estado": 400, "contiene": ["codigo"]},
        "cubre": ["RF-01", "RF-04", "CA-04"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "pregunta de solo espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "     "},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-03", "CA-02"],
    },
    {
        "id": "MP-08",
        "tipo": "borde",
        "escenario": "id de documento con hexadecimal en mayusculas",
        "peticion": {
            "metodo": "GET",
            "ruta": "/documentos/DOC-ABCDEF123456",
        },
        "esperado": {"estado": 422, "contiene": ["documento_id"]},
        "cubre": ["RF-01", "RF-03"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "id bien formado de un documento que no existe",
        "peticion": {
            "metodo": "GET",
            "ruta": "/documentos/DOC-000000000000",
        },
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-01", "RF-04"],
    },
    {
        "id": "MP-10",
        "tipo": "borde",
        "escenario": "dos caracteres rodeados de espacios",
        "peticion": {
            "metodo": "POST",
            "ruta": "/consultas",
            "json": {"pregunta": "  ab  "},
        },
        "esperado": {"estado": 422, "contiene": ["pregunta"]},
        "cubre": ["RF-03", "CA-02"],
    },
]
