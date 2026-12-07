# Medición del verificador de ejecución

Dos corridas HTTP independientes. La primera también alimenta la tabla automática del registro; no es una respuesta reutilizada del modelo.

```json
{
  "cumplidas": 3,
  "total": 5,
  "comprobaciones": [
    {
      "codigo": "EJE-1",
      "pasa": true,
      "detalle": "14 escenarios en 7 categorías"
    },
    {
      "codigo": "EJE-2",
      "pasa": true,
      "detalle": "5 filas; 3 mejora(s) conservada(s)"
    },
    {
      "codigo": "EJE-3",
      "pasa": true,
      "detalle": "la interfaz y la API responden en /salud"
    },
    {
      "codigo": "EJE-4",
      "pasa": false,
      "detalle": "13 de 14; fallan ['E-13']"
    },
    {
      "codigo": "EJE-5",
      "pasa": false,
      "detalle": "dos corridas dieron resultados distintos"
    }
  ],
  "primera": [
    {
      "id": "E-01",
      "categoria": "frecuente",
      "descripcion": "intervalo de tomas",
      "estado": 200,
      "ms": 4325,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nSe trata de una nota simulada para probar el prototipo y no describe una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    },
    {
      "id": "E-02",
      "categoria": "frecuente",
      "descripcion": "filtro de la toma A2",
      "estado": 200,
      "ms": 3294,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 1,
            "extracto": "# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24",
            "tipo_evidencia": "estructura_local"
          }
        ],
        "respuesta": "El filtro que figura en la toma A2 es rojo.\n\nEl filtro de una toma no indica a qué hora se hizo.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-03",
      "categoria": "variante",
      "descripcion": "misma pregunta en mayúsculas",
      "estado": 200,
      "ms": 3640,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nLos datos provienen de una nota simulada para probar el prototipo.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    },
    {
      "id": "E-04",
      "categoria": "variante",
      "descripcion": "espacios alrededor de la pregunta",
      "estado": 200,
      "ms": 3577,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "En la toma A2 figura el filtro rojo.\n\nEl documento es una nota simulada e inventada para probar la lectura de archivos que no contiene mediciones astronómicas reales.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-05",
      "categoria": "variante",
      "descripcion": "intervalo sin tilde",
      "estado": 200,
      "ms": 3779,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nLos datos provienen de una nota simulada para probar el prototipo y no describen una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    },
    {
      "id": "E-06",
      "categoria": "variante",
      "descripcion": "filtro con otra redacción",
      "estado": 200,
      "ms": 3295,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "En la toma A2 se usó el filtro rojo.\n\nLos datos provienen de una nota simulada e inventada para probar la lectura de un archivo.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-07",
      "categoria": "compuesta",
      "descripcion": "intervalo y filtro en una pregunta",
      "estado": 200,
      "ms": 4609,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          },
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "Las tomas se planifican cada 10 minutos y en la toma A2 figura el filtro rojo.\n\nLos datos provienen de una nota simulada y un registro inventado para probar el prototipo.",
        "fuentes": [
          "plan_transito.txt",
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-08",
      "categoria": "fuera de alcance",
      "descripcion": "pregunta sobre el Sol",
      "estado": 200,
      "ms": 3661,
      "motivos": [],
      "cuerpo": {
        "evidencias": [],
        "respuesta": "No tengo información suficiente y verificada para responder esto.",
        "fuentes": []
      }
    },
    {
      "id": "E-09",
      "categoria": "fuera de alcance",
      "descripcion": "masa de Júpiter",
      "estado": 200,
      "ms": 2947,
      "motivos": [],
      "cuerpo": {
        "evidencias": [],
        "respuesta": "No tengo información suficiente y verificada para responder esto.",
        "fuentes": []
      }
    },
    {
      "id": "E-10",
      "categoria": "sin mezcla",
      "descripcion": "filtro sin arrastrar el intervalo",
      "estado": 200,
      "ms": 3251,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 1,
            "extracto": "# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24",
            "tipo_evidencia": "estructura_local"
          }
        ],
        "respuesta": "El filtro que figura en la toma A2 es rojo.\n\nEl filtro de una toma no indica a qué hora se hizo.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-11",
      "categoria": "error esperado",
      "descripcion": "pregunta vacía",
      "estado": 422,
      "ms": 6,
      "motivos": [],
      "cuerpo": {
        "codigo": "entrada_invalida",
        "mensaje": "La petición no cumple el formato esperado.",
        "campos": [
          {
            "campo": "pregunta",
            "problema": "String should have at least 3 characters"
          }
        ]
      }
    },
    {
      "id": "E-12",
      "categoria": "error esperado",
      "descripcion": "pregunta de 600 caracteres",
      "estado": 422,
      "ms": 8,
      "motivos": [],
      "cuerpo": {
        "codigo": "entrada_invalida",
        "mensaje": "La petición no cumple el formato esperado.",
        "campos": [
          {
            "campo": "pregunta",
            "problema": "String should have at most 500 characters"
          }
        ]
      }
    },
    {
      "id": "E-13",
      "categoria": "control",
      "descripcion": "hora de A2 no informada",
      "estado": 200,
      "ms": 3783,
      "motivos": [
        "falta 'No tengo información suficiente y verificada para responder esto.' en respuesta",
        "fuentes ['registro_sesion.md']; esperadas []"
      ],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "Los fragmentos no indican la hora en la que se hizo la toma A2.\n\nEl registro de la sesión indica que la toma A2 utilizó el filtro rojo y tiene la nota de cielo despejado, pero no especifica la hora.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-14",
      "categoria": "control",
      "descripcion": "intervalo con otra redacción",
      "estado": 200,
      "ms": 3614,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nSe trata de una nota simulada para probar el prototipo que no describe una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    }
  ],
  "segunda": [
    {
      "id": "E-01",
      "categoria": "frecuente",
      "descripcion": "intervalo de tomas",
      "estado": 200,
      "ms": 3765,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nLos datos provienen de una nota simulada para probar el prototipo que no describe una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    },
    {
      "id": "E-02",
      "categoria": "frecuente",
      "descripcion": "filtro de la toma A2",
      "estado": 200,
      "ms": 3789,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "En la toma A2 figura el filtro rojo.\n\nSegún la nota simulada del registro de una sesión de práctica, la toma A2 corresponde al filtro rojo.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-03",
      "categoria": "variante",
      "descripcion": "misma pregunta en mayúsculas",
      "estado": 200,
      "ms": 4539,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nLos datos provienen de una nota simulada para probar el prototipo y no describen una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    },
    {
      "id": "E-04",
      "categoria": "variante",
      "descripcion": "espacios alrededor de la pregunta",
      "estado": 200,
      "ms": 3645,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "En la toma A2 figura el filtro rojo.\n\nLos datos proceden de una nota simulada e inventada para probar la lectura de archivos y no contienen mediciones astronómicas reales.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-05",
      "categoria": "variante",
      "descripcion": "intervalo sin tilde",
      "estado": 200,
      "ms": 3744,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nLa nota se presenta como simulada para probar el prototipo y no describe una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    },
    {
      "id": "E-06",
      "categoria": "variante",
      "descripcion": "filtro con otra redacción",
      "estado": 200,
      "ms": 3699,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "En la toma A2 se usó el filtro rojo.\n\nLos datos provienen de una nota simulada e inventada para probar la lectura de archivos y no corresponden a mediciones astronómicas reales.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-07",
      "categoria": "compuesta",
      "descripcion": "intervalo y filtro en una pregunta",
      "estado": 200,
      "ms": 4550,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          },
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "ruta": [
                  "Registro de una sesión de práctica"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24"
          }
        ],
        "respuesta": "Las tomas se planifican cada 10 minutos y en la toma A2 figura el filtro rojo.\n\nLos datos provienen de una nota simulada y de una sesión de práctica inventadas para probar el prototipo y la lectura de un archivo Markdown, por lo que no describen observaciones científicas reales.",
        "fuentes": [
          "plan_transito.txt",
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-08",
      "categoria": "fuera de alcance",
      "descripcion": "pregunta sobre el Sol",
      "estado": 200,
      "ms": 3660,
      "motivos": [],
      "cuerpo": {
        "evidencias": [],
        "respuesta": "No tengo información suficiente y verificada para responder esto.",
        "fuentes": []
      }
    },
    {
      "id": "E-09",
      "categoria": "fuera de alcance",
      "descripcion": "masa de Júpiter",
      "estado": 200,
      "ms": 2248,
      "motivos": [],
      "cuerpo": {
        "evidencias": [],
        "respuesta": "No tengo información suficiente y verificada para responder esto.",
        "fuentes": []
      }
    },
    {
      "id": "E-10",
      "categoria": "sin mezcla",
      "descripcion": "filtro sin arrastrar el intervalo",
      "estado": 200,
      "ms": 2239,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 1,
            "extracto": "# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Registro de una sesión de práctica",
                "linea_inicio": 1,
                "linea_fin": 8
              }
            ],
            "version_documento": "5c9b036cabc5cb3ee4594a813fe60f8cfe639f169d3d3cb2410e14dcb9e6ae24",
            "tipo_evidencia": "estructura_local"
          }
        ],
        "respuesta": "En la toma A2 figura el filtro rojo.\n\nEl filtro de una toma no indica a qué hora se hizo.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-11",
      "categoria": "error esperado",
      "descripcion": "pregunta vacía",
      "estado": 422,
      "ms": 8,
      "motivos": [],
      "cuerpo": {
        "codigo": "entrada_invalida",
        "mensaje": "La petición no cumple el formato esperado.",
        "campos": [
          {
            "campo": "pregunta",
            "problema": "String should have at least 3 characters"
          }
        ]
      }
    },
    {
      "id": "E-12",
      "categoria": "error esperado",
      "descripcion": "pregunta de 600 caracteres",
      "estado": 422,
      "ms": 22,
      "motivos": [],
      "cuerpo": {
        "codigo": "entrada_invalida",
        "mensaje": "La petición no cumple el formato esperado.",
        "campos": [
          {
            "campo": "pregunta",
            "problema": "String should have at most 500 characters"
          }
        ]
      }
    },
    {
      "id": "E-13",
      "categoria": "control",
      "descripcion": "hora de A2 no informada",
      "estado": 200,
      "ms": 2975,
      "motivos": [],
      "cuerpo": {
        "evidencias": [],
        "respuesta": "No tengo información suficiente y verificada para responder esto.",
        "fuentes": []
      }
    },
    {
      "id": "E-14",
      "categoria": "control",
      "descripcion": "intervalo con otra redacción",
      "estado": 200,
      "ms": 3716,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real.",
            "secciones": [
              {
                "id": "s1",
                "titulo": "Documento",
                "ruta": [
                  "Documento"
                ],
                "tipo": "otra",
                "linea_inicio": 1,
                "linea_fin": 3
              }
            ],
            "version_documento": "aa14f37c4bee1e4b5fd3251f92c43fcb04cd3ec9371e6886df30915d32a820ae"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nLa nota se presenta como simulada para probar el prototipo y no describe una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    }
  ]
}
```
