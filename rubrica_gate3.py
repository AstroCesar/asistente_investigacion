"""Rubrica del Gate 3: criterios, pesos, exigencia y lo que no se compensa.

Los pesos y la exigencia son los de la Matriz DI del programa: ocho
dimensiones que suman 100 y una escala de 1,0 a 7,0 con 60 % de
exigencia, de modo que 60 puntos de 100 equivalen a la nota 4,0, la
minima para aprobar. Los criterios no compensables son una propuesta
del equipo de diseno instruccional que el validador debe confirmar: si
cambian, se cambian aqui y el verificador no se toca.

Dos de ellos los ajuste, y dejo escrito quien lo decidio y por que:

- NC-3 decia "la demo se ejecuta en vivo, no sobre material grabado".
  La defensa presencial se quito y el profesor sugirio entregarla
  grabada; entiendo que la mayoria lo hara asi, aunque no se si es
  obligatorio ni si ademas bajaran el repositorio para probarlo. Como
  no lo se con certeza, no afirmo el formato: dejo el criterio puesto
  en lo que si importa, que la demostracion recorra la solucion
  construida, y que el formato lo juzgue quien evalue.
- NC-4 pide "sin credenciales ni datos reales". Lo de las credenciales
  lo dejo igual, que es lo que mas me importa. Lo del corpus lo matizo:
  los mios son articulos de astronomia publicados, no datos simulados.
  Entiendo que el riesgo que persigue el criterio son datos personales
  o confidenciales, y eso no lo tengo, pero prefiero decir lo que hay
  antes que firmar que son inventados.
"""

UMBRAL = 60

CRITERIOS = [
    {
        "id": "C1",
        "nombre": "Problema, requerimientos y arquitectura",
        "peso": 10,
        "fuentes": ["ficha", "decisiones"],
    },
    {
        "id": "C2",
        "nombre": "Funcionamiento end-to-end",
        "peso": 25,
        "fuentes": ["frio", "demo", "stack", "ejecucion"],
    },
    {
        "id": "C3",
        "nombre": "Integracion IA, orquestacion y RAG",
        "peso": 15,
        "fuentes": ["mitigaciones", "ia"],
    },
    {
        "id": "C4",
        "nombre": "Backend FastAPI y Docker",
        "peso": 15,
        "fuentes": ["servicio", "api_md", "dockerfile", "compose"],
    },
    {
        "id": "C5",
        "nombre": "QA, pruebas y evaluacion de calidad",
        "peso": 10,
        "fuentes": ["pytest", "matriz", "parciales"],
    },
    {
        "id": "C6",
        "nombre": "Seguridad, riesgos y trazabilidad",
        "peso": 10,
        "fuentes": ["riesgos", "secretos", "registro"],
    },
    {
        "id": "C7",
        "nombre": "Documentacion tecnica",
        "peso": 5,
        "fuentes": ["readme", "transferencia"],
    },
    {
        "id": "C8",
        "nombre": "Demo y defensa tecnica",
        "peso": 10,
        "fuentes": ["guion", "demo", "respaldo"],
    },
]

NO_COMPENSABLES = [
    {
        "id": "NC-1",
        "nombre": "La solucion se ejecuta de punta a punta "
                  "en el entorno contenerizado",
        "fuentes": ["frio", "demo", "stack", "ejecucion"],
    },
    {
        "id": "NC-2",
        "nombre": "El servicio expone endpoints funcionales y validados",
        "fuentes": ["servicio"],
    },
    {
        "id": "NC-3",
        "nombre": "La demostracion recorre la solucion construida "
                  "de punta a punta",
        "fuentes": [],
        "evaluador": "Que la demostracion recorra esta solucion y "
                     "no material de otro proyecto. El formato lo "
                     "sugirio el profesor; entiendo que suele ser "
                     "grabada, pero eso lo confirma quien evalue.",
    },
    {
        "id": "NC-4",
        "nombre": "Sin credenciales ni datos reales en el repositorio "
                  "ni en el corpus",
        "fuentes": ["secretos"],
        "evaluador": "Que el corpus no tenga datos personales ni "
                     "confidenciales. Los mios son articulos de "
                     "astronomia publicados; no son simulados, y "
                     "prefiero decirlo asi que firmar que lo son.",
    },
]

ENTREGABLES = [
    ("Codigo y contenedor",
     ["Dockerfile", "compose.yaml", "servicio/main.py"]),
    ("README tecnico", ["README.md"]),
    ("Matrices de prueba y riesgo",
     ["docs/matriz_pruebas.md", "docs/matriz_riesgos.md"]),
    ("Demo", ["ensayo_demo.py", "docs/demo_respaldo.md"]),
    ("Presentacion ejecutiva", ["docs/defensa.md"]),
]
