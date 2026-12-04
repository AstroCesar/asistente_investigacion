# Medición del verificador de ejecución

Dos corridas HTTP independientes. La primera también alimenta la tabla automática del registro; no es una respuesta reutilizada del modelo.

```json
{
  "cumplidas": 5,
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
      "detalle": "4 filas; 2 mejora(s) conservada(s)"
    },
    {
      "codigo": "EJE-3",
      "pasa": true,
      "detalle": "la interfaz y la API responden en /salud"
    },
    {
      "codigo": "EJE-4",
      "pasa": true,
      "detalle": "14 de 14 escenarios cumplidos"
    },
    {
      "codigo": "EJE-5",
      "pasa": true,
      "detalle": "dos corridas iguales; 14 de 14 como en la bitácora"
    }
  ],
  "primera": [
    {
      "id": "E-01",
      "categoria": "frecuente",
      "descripcion": "intervalo de tomas",
      "estado": 200,
      "ms": 6144,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.",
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
      "ms": 7478,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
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
      "ms": 6133,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.",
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
      "ms": 3919,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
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
      "ms": 6503,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.",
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
      "ms": 6988,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
          }
        ],
        "respuesta": "En la toma A2 se usó el filtro rojo.",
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
      "ms": 6528,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          },
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos y en la toma A2 figura el filtro rojo.",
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
      "ms": 8224,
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
      "ms": 6592,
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
      "ms": 7086,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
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
      "ms": 7646,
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
      "ms": 5064,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Según la nota simulada para probar el prototipo, se planifican tomas cada 10 minutos.",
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
      "ms": 8775,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.",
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
      "ms": 7161,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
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
      "ms": 7344,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.",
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
      "ms": 5375,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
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
      "ms": 7112,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Para ensayar una observación de tránsito se planifican tomas cada 10 minutos.",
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
      "ms": 5444,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
          }
        ],
        "respuesta": "En la toma A2 se usó el filtro rojo.",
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
      "ms": 8396,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          },
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
          }
        ],
        "respuesta": "Según la nota simulada, las tomas se planifican cada 10 minutos. En la toma A2 figura el filtro rojo.",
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
      "ms": 7542,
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
      "ms": 8214,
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
      "ms": 8842,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "registro_sesion.md",
            "fragmento": 2,
            "extracto": "# Registro de una sesión de práctica\n\nEsta tabla es inventada para probar la lectura de un archivo Markdown. No contiene mediciones astronómicas reales.\n\n# Registro de una sesión de práctica\n| Toma | Filtro | Nota |\n| --- | --- | --- |\n| A1 | azul | Prueba de enfoque |\n| A2 | rojo | Cielo despejado |"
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
      "ms": 12494,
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
      "ms": 13322,
      "motivos": [],
      "cuerpo": {
        "evidencias": [
          {
            "fuente": "plan_transito.txt",
            "fragmento": 1,
            "extracto": "Nota simulada para probar el prototipo. No describe una observación científica real.\n\nPara ensayar una observación de tránsito se planifican tomas cada 10 minutos. Se anota la hora de cada toma. Esta práctica no confirma la detección de un planeta real."
          }
        ],
        "respuesta": "Según la nota simulada, se planifican tomas cada 10 minutos.",
        "fuentes": [
          "plan_transito.txt"
        ]
      }
    }
  ]
}
```
