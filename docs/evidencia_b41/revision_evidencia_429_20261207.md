# Repetición interrumpida por el límite del proveedor

Código `92ccedf`, 7 de diciembre de 2026. Con cinco segundos entre escenarios, las corridas dieron 13/14 y 14/14. E-05 recibió HTTP 503; el registro técnico de la API identificó un error 429 del proveedor, sin marcar cuota diaria. E-13 devolvió la abstención sin citas en ambas. Las expectativas se mantuvieron. Se conserva el intento completo antes de repetir una sola vez con veinte segundos entre preguntas.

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
      "detalle": "7 filas; 5 mejora(s) conservada(s)"
    },
    {
      "codigo": "EJE-3",
      "pasa": true,
      "detalle": "la interfaz y la API responden en /salud"
    },
    {
      "codigo": "EJE-4",
      "pasa": false,
      "detalle": "13 de 14; fallan ['E-05']"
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
      "ms": 21190,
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
      "id": "E-02",
      "categoria": "frecuente",
      "descripcion": "filtro de la toma A2",
      "estado": 200,
      "ms": 18633,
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
        "respuesta": "En la toma A2 figura el filtro rojo.",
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
      "ms": 24716,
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
        "respuesta": "Las tomas se planifican cada 10 minutos para ensayar una observación de tránsito.\n\nSe trata de una nota simulada para probar el prototipo que no describe una observación científica real.",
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
      "ms": 15579,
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
        "respuesta": "En la toma A2 figura el filtro rojo.",
        "fuentes": [
          "registro_sesion.md"
        ]
      }
    },
    {
      "id": "E-05",
      "categoria": "variante",
      "descripcion": "intervalo sin tilde",
      "estado": 503,
      "ms": 202,
      "motivos": [
        "HTTP 503; esperado 200",
        "falta respuesta de texto",
        "fuentes no es una lista de textos"
      ],
      "cuerpo": {
        "codigo": "modelo_no_disponible",
        "mensaje": "El modo solicitado no está disponible: el proveedor está limitando las consultas; espera antes de volver a intentar."
      }
    },
    {
      "id": "E-06",
      "categoria": "variante",
      "descripcion": "filtro con otra redacción",
      "estado": 200,
      "ms": 19380,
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
        "respuesta": "En la toma A2 se usó el filtro rojo.\n\nSe especifica el filtro utilizado para la toma indicada según el registro.",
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
      "ms": 17578,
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
            "fragmento": 3,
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
        "respuesta": "Las tomas se planifican cada 10 minutos y en la toma A2 figura el filtro rojo.\n\nLos datos proceden de una nota simulada y de un registro de sesión inventado para pruebas.",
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
      "ms": 17220,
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
      "ms": 12044,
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
      "ms": 17256,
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
        "respuesta": "En la toma A2 figura el filtro rojo.",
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
      "ms": 7,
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
      "ms": 24,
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
      "ms": 14332,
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
      "ms": 9394,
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
        "respuesta": "Las tomas se planifican cada 10 minutos.\n\nLos datos provienen de una nota simulada para probar el prototipo y no describen una observación científica real.",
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
      "ms": 13769,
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
      "id": "E-02",
      "categoria": "frecuente",
      "descripcion": "filtro de la toma A2",
      "estado": 200,
      "ms": 15317,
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
        "respuesta": "En la toma A2 figura el filtro rojo.",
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
      "ms": 18398,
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
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.\n\nSe trata de una nota simulada para probar el prototipo.",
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
      "ms": 18650,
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
        "respuesta": "En la toma A2 figura el filtro rojo.",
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
      "ms": 21821,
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
        "respuesta": "Las tomas se planifican cada 10 minutos.\n\nSegun se indica en la nota simulada, esta se utiliza para ensayar una observacion de transito.",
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
      "ms": 21307,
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
        "respuesta": "En la toma A2 se usó el filtro rojo.\n\nLos datos provienen de una sesión descrita en una tabla inventada para probar la lectura de archivos Markdown, según consta en la nota.",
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
      "ms": 19618,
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
            "fragmento": 3,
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
        "respuesta": "Las tomas se planifican cada 10 minutos y en la toma A2 figura el filtro rojo.\n\nLos datos proceden de una nota simulada y de una sesión de práctica inventadas para probar prototipos y archivos.",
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
      "ms": 3074,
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
      "ms": 7654,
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
      "ms": 21164,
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
        "respuesta": "En la toma A2 figura el filtro rojo.",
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
      "ms": 4917,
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
      "ms": 19760,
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
        "respuesta": "Las tomas se planifican cada 10 minutos.\n\nSe trata de una nota simulada para probar el prototipo que no describe una observación científica real.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    }
  ]
}
```
