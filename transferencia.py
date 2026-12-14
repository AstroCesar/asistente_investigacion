"""Registro de las pruebas de transferencia de este proyecto.

Alguien que no escribio los documentos los usa para poner el proyecto
en marcha, y aqui queda lo que le paso. Se anota lo que ocurrio, no lo
que el documento queria decir.

Lo que no pude hacer, y lo digo aqui porque cambia como se lee esto:
el enunciado pide una persona ajena, de preferencia otro estudiante,
cronometrada. No tengo esa persona todavia. Inventarle un nombre y unos
minutos seria escribir un registro falso, que es justo lo contrario de
lo que esta actividad enseña. Lo que si tengo son tres lecturas reales
de documentos que yo escribi, hechas por quien no los escribio, y son
las que estan abajo. Cuando consiga a alguien, se agrega su pasada a
PASADAS con sus minutos y se vuelve a ejecutar; no hay que tocar nada
mas.

Por eso dos campos difieren del enunciado:

- "minutos" puede ser None. Ninguna de estas lecturas estuvo
  cronometrada, y poner un numero inventado romperia el registro
  entero. Cuando vale None, la meta no mira el tiempo y lo dice.
- La meta añade "documentacion_abierta". Sin cronometro y sin un lector
  que interrumpa, el tiempo y las preguntas no distinguen una pasada de
  otra: las tres dan cero preguntas porque ninguna lectura podia
  preguntarme. Lo que si distingue es lo que cada pasada encontro. Una
  pasada cumple cuando llega a la primera respuesta y no deja ningun
  hallazgo de documentacion ni de entorno. Es la misma idea del
  enunciado, medida con lo que de verdad tengo.

Cada pasada lleva su propio lector, porque no fue el mismo.
"""

LECTOR = (
    "Once lecturas en frio de quien no escribio los documentos y "
    "cuatro pasadas de un amigo que no conoce el proyecto, con su "
    "propia IA y solo el README y docs/api.md"
)
META = {"minutos": 30, "preguntas": 0, "documentacion_abierta": 0}
CAUSAS = ("documentacion", "entorno", "expectativa", "producto")
ESTADOS = ("resuelta", "declarada")

PASADAS = [
    {
        "numero": 1,
        "lector": "yo en otro computador, guiado por otra IA, con el "
        "README solamente",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 2,
        "lector": "Codex, leyendo solo el README, sin ver el codigo",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 3,
        "lector": "Codex, leyendo el README y docs/api.md, sin ver el "
        "codigo",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 4,
        "lector": "Codex otra vez, con el README y docs/api.md ya "
        "corregidos",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 5,
        "lector": "Codex, tercera lectura, buscando solo "
        "contradicciones y promesas incumplidas",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 6,
        "lector": "Codex, cuarta lectura, con el alcance del "
        "documento ya declarado",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 7,
        "lector": "Codex, quinta lectura, avisado de que dos frases "
        "sobre cosas distintas no son una contradiccion",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 8,
        "lector": "Codex, sexta lectura, sobre la frase que llevaba "
        "cuatro pasadas mal",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 9,
        "lector": "Codex, septima lectura",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 10,
        "lector": "Codex, octava lectura",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 11,
        "lector": "Codex, novena lectura: sin hallazgos de "
        "documentacion",
        "minutos": None,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 12,
        "lector": "un amigo que no conoce el proyecto, con su "
        "propia IA y solo el README y docs/api.md",
        "minutos": 11,
        "preguntas_al_autor": 2,
        "llego_a_respuesta": True,
    },
    {
        "numero": 13,
        "lector": "el mismo amigo, desde un clon nuevo, sobre los "
        "documentos ya corregidos",
        "minutos": 2,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 14,
        "lector": "el mismo amigo, tercer clon nuevo, sobre el aviso "
        "ya movido de sitio",
        "minutos": 2,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
    {
        "numero": 15,
        "lector": "el mismo amigo, cuarto clon nuevo, sin un solo "
        "tropiezo que contar",
        "minutos": 2,
        "preguntas_al_autor": 0,
        "llego_a_respuesta": True,
    },
]

OBSERVACIONES = [
    # --- Pasada 1: el otro computador -------------------------------
    {
        "id": "T-01",
        "pasada": 1,
        "momento": "cargar el catalogo",
        "que_paso": "El README mandaba cargar los archivos de uno en "
        "uno, con un curl por archivo. Con cien articulos eso no se "
        "puede hacer.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Una linea que recorre la carpeta entera y carga "
        "cada archivo que encuentra.",
        "verificacion": ("README.md", "Recurse -Include"),
        "estado": "resuelta",
    },
    {
        "id": "T-02",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "No sabia que catalogo estaba activo al preguntar. "
        "Uno pregunta y ya; no eligio ningun catalogo.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Reclasificada al registrar las limitaciones: el "
        "dato si existe. /salud devuelve el catalogo activo en modo "
        "real y cada respuesta cita sus fuentes; lo que faltaba era "
        "decirlo. La tabla de campos de la respuesta, que anadi en la "
        "pasada 3, lo documenta. No es del producto.",
        "verificacion": ("docs/api.md", "seleccionado en el modo real"),
        "estado": "resuelta",
    },
    {
        "id": "T-03",
        "pasada": 1,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto varias veces cuantos cumulos contiene la "
        "tabla y nunca obtuvo el numero.",
        "pregunto": False,
        "causa": "producto",
        "arreglo": "Se declara como limitacion: las tablas se "
        "fragmentan por objeto y ninguna porcion tiene la tabla entera.",
        "ref": "LIM-01",
        "estado": "declarada",
    },
    # --- Pasada 2: Codex con el README viejo ------------------------
    {
        "id": "T-04",
        "pasada": 2,
        "momento": "instalar",
        "que_paso": "Encontro antes el bloque de verificadores que la "
        "instalacion, y los ejecuto sin tener las dependencias.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Seccion propia de instalacion, antes de todo lo "
        "que haya que ejecutar.",
        "verificacion": ("README.md", "Instalación para desarrollo"),
        "estado": "resuelta",
    },
    {
        "id": "T-05",
        "pasada": 2,
        "momento": "instalar",
        "que_paso": "La activacion del entorno fallo por la politica "
        "de ejecucion de PowerShell y se quedo ahi.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "La salida sin activar el entorno, llamando al "
        "python del propio .venv.",
        "verificacion": ("README.md", "ejecución de scripts está deshabilitada"),
        "estado": "resuelta",
    },
    {
        "id": "T-06",
        "pasada": 2,
        "momento": "arrancar",
        "que_paso": "Arranco en modo real sin tener clave, porque el "
        "README no ofrecia otra cosa.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Decir que sin clave se arranca en modo de "
        "practica y como se pide.",
        "verificacion": ("README.md", "MODELO=simulado"),
        "estado": "resuelta",
    },
    {
        "id": "T-07",
        "pasada": 2,
        "momento": "configurar",
        "que_paso": "EMBEDDING_MODEL figuraba como configurable y por "
        "el camino documentado, Docker, no llegaba al contenedor.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La variable se pasa al servicio en compose.yaml, "
        "asi que lo que el documento promete es cierto.",
        "verificacion": ("compose.yaml", "EMBEDDING_MODEL"),
        "estado": "resuelta",
    },
    {
        "id": "T-08",
        "pasada": 2,
        "momento": "configurar",
        "que_paso": "La linea de TRAZAS_HABILITADAS estaba escrita "
        "como en bash y en PowerShell no hace nada.",
        "pregunto": False,
        "causa": "entorno",
        "arreglo": "Escrita con la sintaxis de PowerShell, que es la "
        "terminal del resto del README.",
        "verificacion": ("README.md", "env:TRAZAS_HABILITADAS"),
        "estado": "resuelta",
    },
    {
        "id": "T-09",
        "pasada": 2,
        "momento": "cargar el catalogo",
        "que_paso": "El README decia que la carga responde 201 y curl "
        "no imprime el codigo, asi que no supo si habia ido bien.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Decir cual es la señal de que fue bien y como se "
        "pide el codigo HTTP si se quiere ver.",
        "verificacion": ("README.md", "http_code"),
        "estado": "resuelta",
    },
    {
        "id": "T-10",
        "pasada": 2,
        "momento": "hacer preguntas",
        "que_paso": "Para ver una abstencion tuvo que inventarse una "
        "pregunta: el README no daba ninguna concreta.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Una pregunta medida, con la respuesta que da y "
        "las fuentes vacias.",
        "verificacion": ("README.md", "masa de Júpiter"),
        "estado": "resuelta",
    },
    {
        "id": "T-11",
        "pasada": 2,
        "momento": "comprobar",
        "que_paso": "Ejecuto el verificador del registro antes de "
        "rellenar los tres campos a mano, y fallo.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "El bloque se parte en dos y se dice que ahi hay "
        "una parada a mano.",
        "verificacion": ("README.md", "una parada a mano"),
        "estado": "resuelta",
    },
    # --- Pasada 3: Codex con el README y la referencia --------------
    {
        "id": "T-12",
        "pasada": 3,
        "momento": "usar la API",
        "que_paso": "No sabia que es revision_recuperacion, ni que "
        "significa estado, ni si fuentes sigue siendo una lista de "
        "nombres: la referencia no documentaba el cuerpo que devuelve "
        "cada operacion.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Cada operacion lleva la tabla de los campos que "
        "devuelve, sacada del contrato como el resto.",
        "verificacion": ("docs/api.md", "Cuerpo de la respuesta correcta"),
        "estado": "resuelta",
    },
    {
        "id": "T-13",
        "pasada": 3,
        "momento": "probar un error",
        "que_paso": "La referencia decia que todos los errores tienen "
        "la misma forma, y el 503 de /salud devuelve estado y motivo, "
        "no codigo y mensaje.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "El generador mira que respuestas usan ese cuerpo, "
        "las enumera y nombra aparte la que no.",
        "verificacion": ("docs/api.md", "No la tienen"),
        "estado": "resuelta",
    },
    {
        "id": "T-14",
        "pasada": 3,
        "momento": "arrancar",
        "que_paso": "La referencia decia que el modo de practica es "
        "como arranca un clon recien bajado, y .env.example trae "
        "MODELO=real.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Decir que sin archivo .env la variable no existe y "
        "el valor por defecto es simulado, y que la plantilla pide el "
        "modo real.",
        "verificacion": ("docs/api.md", "cuando nadie la define"),
        "estado": "resuelta",
    },
    {
        "id": "T-15",
        "pasada": 3,
        "momento": "usar la API",
        "que_paso": "Busco autenticacion, una operacion para listar "
        "los documentos cargados y como se traduce el 429 del "
        "proveedor. Nada de eso existe.",
        "pregunto": False,
        "causa": "expectativa",
        "arreglo": "La referencia dice que esas cuatro operaciones son "
        "toda la API y nombra lo que no hay.",
        "verificacion": ("docs/api.md", "son toda la API"),
        "estado": "resuelta",
    },
    # --- Pasada 4: Codex con los documentos corregidos -------------
    {
        "id": "T-16",
        "pasada": 4,
        "momento": "arrancar",
        "que_paso": "El README decia que los dos 503 son lo que le "
        "pasa a quien arranca sin configurar nada, y dos paginas antes "
        "decia que asi se arranca en modo de practica.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Corregida la frase: sin archivo .env el valor por "
        "defecto es practica; el 503 sale al pedir el modo real sin "
        "configurarlo. Era el mismo error que ya habia corregido en la "
        "referencia y deje sin corregir aqui.",
        "verificacion": ("README.md", "Sin un archivo `.env` eso no pasa"),
        "estado": "resuelta",
    },
    {
        "id": "T-17",
        "pasada": 4,
        "momento": "usar la API",
        "que_paso": "La tabla de campos decia que es cada uno pero no "
        "de que tipo, asi que no sabia si evidencias es una lista ni si "
        "revision_recuperacion puede faltar.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Columna de tipo en la tabla de cada respuesta, "
        "sacada del contrato, con las alternativas que admite.",
        "verificacion": ("docs/api.md", "| Campo | Tipo | Descripcion |"),
        "estado": "resuelta",
    },
    {
        "id": "T-18",
        "pasada": 4,
        "momento": "cargar el catalogo",
        "que_paso": "No sabia si subir otra vez un archivo con el mismo "
        "nombre conserva su identificador o genera uno nuevo.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Un ejemplo que carga el mismo archivo dos veces y "
        "devuelve el mismo identificador.",
        "verificacion": ("docs/api.md", "E-13"),
        "estado": "resuelta",
    },
    {
        "id": "T-19",
        "pasada": 4,
        "momento": "usar la API",
        "que_paso": "Busco el limite de tamano de un archivo, el cuerpo "
        "del 503 por cuota y el contenido de catalogo en modo real. Nada "
        "de eso sale, y el documento no decia que no saldria.",
        "pregunto": False,
        "causa": "expectativa",
        "arreglo": "Una seccion que dice que no muestra el documento y "
        "por que: los ejemplos corren en modo de practica.",
        "verificacion": ("docs/api.md", "Lo que este documento no muestra"),
        "estado": "resuelta",
    },
    {
        "id": "T-20",
        "pasada": 4,
        "momento": "entender el proyecto",
        "que_paso": "Leyo una contradiccion donde no la hay: entendio "
        "que los dos caminos del servicio son dos ramas que se saltan la "
        "comprobacion de fundamentacion.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La frase dice ahora que la comprobacion guarda "
        "todo lo que escribe el modelo, de modo que cubre el modo "
        "real entero, y que en practica no hay nada que fundamentar "
        "porque ningun modelo escribe. Mi primer intento afirmaba que "
        "los dos caminos pasaban por ella y eso era falso; ver T-27.",
        "verificacion": ("README.md", "la puerta de dentro, no la de "
                         "salida"),
        "estado": "resuelta",
    },
    # --- Pasada 5: Codex con los documentos de la pasada 4 ---------
    {
        "id": "T-21",
        "pasada": 5,
        "momento": "usar la API",
        "que_paso": "La columna de tipo decia que revision_recuperacion puede estar ausente, y el contrato dice que viene con valor nulo. No es lo mismo para quien programa el cliente.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "El tipo nulo se escribe nulo. Lo habia escrito yo diez minutos antes al anadir la columna.",
        "verificacion": ("docs/api.md", "objeto o nulo"),
        "estado": "resuelta",
    },
    {
        "id": "T-22",
        "pasada": 5,
        "momento": "cargar el catalogo",
        "que_paso": "La referencia decia que recibe TXT o Markdown y no decia que tiene que estar en UTF-8, que es lo que el servicio exige.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La codificacion se anade en el contrato, en servicio/main.py, y de ahi llega sola al documento.",
        "verificacion": ("docs/api.md", "guardado en UTF-8"),
        "estado": "resuelta",
    },
    {
        "id": "T-23",
        "pasada": 5,
        "momento": "usar la API",
        "que_paso": "El README decia que la salida HTTP contiene evidencias, sin acotar el modo, y en practica ese campo no sale.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La frase acota el modo y dice por que en practica no aparece.",
        "verificacion": ("README.md", "en modo real, `evidencias`"),
        "estado": "resuelta",
    },
    {
        "id": "T-24",
        "pasada": 5,
        "momento": "hacer preguntas",
        "que_paso": "El README decia que la respuesta cita docs/datos_prueba/registro_sesion.md y la respuesta HTTP trae registro_sesion.md a secas.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Se dice cual es la ruta del archivo y con que nombre aparece en la respuesta.",
        "verificacion": ("README.md", "por su nombre a secas"),
        "estado": "resuelta",
    },
    {
        "id": "T-25",
        "pasada": 5,
        "momento": "arrancar",
        "que_paso": "El arranque manual decia que queda en modo de practica y la plantilla de configuracion pide el modo real.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Se dice que esa via no lee el archivo .env: lo carga Compose, no uvicorn.",
        "verificacion": ("README.md", "no lee el archivo `.env`"),
        "estado": "resuelta",
    },
    {
        "id": "T-26",
        "pasada": 5,
        "momento": "probar un error",
        "que_paso": "El README hablaba de errores 503 y 504 y la referencia no declara ningun 504.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Se distingue: el 503 es un estado de la API; el 504 lo devuelve el proveedor o la aplicacion por el camino.",
        "verificacion": ("README.md", "no figura en el contrato ni en la referencia"),
        "estado": "resuelta",
    },
    {
        "id": "T-27",
        "pasada": 5,
        "momento": "entender el proyecto",
        "que_paso": "Volvio a marcar la fundamentacion, y esta vez con razon: mi arreglo de T-20 afirmaba que los dos caminos pasan por ella, y servicio/logica.py no la usa en absoluto.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Reescrita con lo que el codigo hace: la comprobacion guarda lo que escribe el modelo, y en practica no escribe ninguno. Arreglar un falso positivo me hizo escribir algo falso.",
        "verificacion": ("README.md", "la puerta de dentro, no la de "
                         "salida"),
        "estado": "resuelta",
    },
    # --- Pasada 6: Codex con los documentos de la pasada 5 ---------
    {
        "id": "T-28",
        "pasada": 6,
        "momento": "probar un error",
        "que_paso": "La referencia decia que cuando el modo real no puede responder sale un 503, y el README hablaba tambien de un 504.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La referencia dice ahora que el 504 no lo produce esta API.",
        "verificacion": ("docs/api.md", "Un 504 no lo produce esta API"),
        "estado": "resuelta",
    },
    {
        "id": "T-29",
        "pasada": 6,
        "momento": "usar la API",
        "que_paso": "El contrato describia evidencias solo como pasajes del modelo, y el README dice que tambien hay evidencias de estructura.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La descripcion del contrato cubre las dos clases, y de ahi llega sola al documento.",
        "verificacion": ("docs/api.md", "datos de estructura local"),
        "estado": "resuelta",
    },
    {
        "id": "T-30",
        "pasada": 6,
        "momento": "configurar",
        "que_paso": "RAG_HABILITADO decia que arrancando a mano hay que ponerla en el .env, y dos secciones mas abajo digo que esa via no lo lee.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Se dice como se pone de verdad: en la propia ventana, porque uvicorn no lee el .env.",
        "verificacion": ("README.md", "uvicorn no lee el"),
        "estado": "resuelta",
    },
    {
        "id": "T-31",
        "pasada": 6,
        "momento": "entender el proyecto",
        "que_paso": "La tabla llamaba a cadena.py la puerta por la que pasan las dos salidas, y el parrafo de arriba dice que hay dos ramas que no la cruzan. Esta vez el lector tenia razon y yo me habia equivocado dos veces seguidas con esta misma frase.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La tabla dice que por ahi pasa lo que escribe el modelo y que las ramas armadas a mano no la cruzan.",
        "verificacion": ("README.md", "pasan las dos salidas antes de "
                         "entregar nada"),
        "estado": "resuelta",
    },
    {
        "id": "T-32",
        "pasada": 6,
        "momento": "usar la API",
        "que_paso": "El README prometia que la referencia trae un ejemplo de cada estado posible, y el 504 del que habla no es un estado de la API.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La promesa se acota a los estados que el contrato declara.",
        "verificacion": ("README.md", "los estados que el contrato declara"),
        "estado": "resuelta",
    },
    {
        "id": "T-33",
        "pasada": 6,
        "momento": "comprobar",
        "que_paso": "Mi arreglo de T-24 escribio un nombre de archivo entre comillas invertidas que no es una ruta, y verificar_readme.py bajo a 7 de 8.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Escrito sin comillas. Lo encontro mi propio verificador, no el lector.",
        "verificacion": ("README.md", "por su nombre a secas, sin la carpeta"),
        "estado": "resuelta",
    },
    # --- Pasada 7: Codex con los documentos de la pasada 6 ---------
    {
        "id": "T-34",
        "pasada": 7,
        "momento": "entender el proyecto",
        "que_paso": "Mi frase decia que la comprobacion cubre el modo "
        "real entero, y dos lineas mas abajo digo que dos ramas de ese "
        "modo arman la respuesta a mano y no la cruzan.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Dicho al reves, que es como es: la comprobacion "
        "guarda lo que escribe un modelo, y lo que no lo escribe no la "
        "cruza, ni el modo de practica ni esas dos ramas. Tercera vez "
        "que toco esta frase y tercera que la dejaba mal.",
        "verificacion": ("README.md", "la puerta de dentro, no la de "
                         "salida"),
        "estado": "resuelta",
    },
    # --- Pasada 8: la frase de la fundamentacion, zanjada -----------
    {
        "id": "T-35",
        "pasada": 8,
        "momento": "entender el proyecto",
        "que_paso": "Mi frase excluia al modo de practica de la "
        "comprobacion, y la tabla de dos lineas mas abajo decia que ese "
        "modo tambien la llama, en _con_respaldo.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Fui al codigo en vez de seguir reescribiendo: "
        "_con_respaldo (servicio/main.py:155) aplica cadena.bloqueos a "
        "todo lo que sale por /consultas, de los dos modos. Lo que esas "
        "dos ramas se saltan es presentar_respuesta, la puerta de "
        "dentro, no la de salida. La frase original de la tabla era la "
        "correcta y la estropee yo en la pasada 6. Cuatro pasadas "
        "girando sobre la misma frase, y lo que la zanjo fue leer el "
        "codigo, no redactarla otra vez.",
        "verificacion": ("README.md", "la ruta HTTP: `_con_respaldo`"),
        "estado": "resuelta",
    },
    # --- Pasada 9 ---------------------------------------------------
    {
        "id": "T-36",
        "pasada": 9,
        "momento": "probar un error",
        "que_paso": "La referencia decia que un 504 no lo produce esta "
        "API y el README decia que lo devuelve el proveedor o la propia "
        "aplicacion. Lei la segunda frase como esta API.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Dicho con precision y comprobado: el servicio no "
        "devuelve 504 en ninguna parte; es uno de los codigos que "
        "recibe del proveedor y reintenta, con su referencia de linea.",
        "verificacion": ("README.md", "recibe del proveedor y reintenta"),
        "estado": "resuelta",
    },
    # --- Pasada 10 --------------------------------------------------
    {
        "id": "T-37",
        "pasada": 10,
        "momento": "hacer preguntas",
        "que_paso": "La referencia decia que no hay forma de pedir una "
        "consulta sobre un documento concreto, y el README trae una "
        "pregunta que dice usa solo esa tabla.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Separadas las dos cosas: no hay un parametro que lo "
        "limite, y pedirlo dentro del texto es una peticion al modelo, "
        "no una garantia.",
        "verificacion": ("docs/api.md", "no una garantia"),
        "estado": "resuelta",
    },
    # --- Pasada 12: el primer lector humano ajeno ------------------
    {
        "id": "T-38",
        "pasada": 12,
        "momento": "clonar",
        "que_paso": "El clon fallo dos veces por la conexion y el backend TLS de Git. Se resolvio cambiando ese backend.",
        "pregunto": True,
        "causa": "entorno",
        "arreglo": "Entrada en problemas frecuentes con el arreglo que le funciono. No es del proyecto, pero le costo tiempo y una pregunta.",
        "verificacion": ("README.md", "backend TLS"),
        "estado": "resuelta",
    },
    {
        "id": "T-39",
        "pasada": 12,
        "momento": "instalar",
        "que_paso": "pip fallo con PermissionError al desempaquetar, porque su usuario no podia escribir en la carpeta temporal. Al quedarse sin entorno tiro del uvicorn del sistema y fallo por una dependencia que si esta declarada.",
        "pregunto": True,
        "causa": "entorno",
        "arreglo": "Entrada en problemas frecuentes que separa la causa del sintoma: la dependencia que falta es consecuencia, no el problema.",
        "verificacion": ("README.md", "PermissionError"),
        "estado": "resuelta",
    },
    {
        "id": "T-40",
        "pasada": 12,
        "momento": "hacer preguntas",
        "que_paso": "Pregunto por el intervalo de las tomas, que el README nombra entre las que el modo de practica reconoce, y el servicio se abstuvo. No pudo explicarselo con los dos documentos.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Tenia razon y el fallo era mio: esa pregunta se responde con otro archivo. Anadida con su archivo y su respuesta medida, y el enlace a las preguntas de evaluacion, que ya estaban en el repositorio y no se citaban desde ninguna parte.",
        "verificacion": ("README.md", "plan_transito.txt"),
        "estado": "resuelta",
    },
    {
        "id": "T-41",
        "pasada": 12,
        "momento": "arrancar",
        "que_paso": "El README abria el arranque con Docker Compose aunque le habian dicho que no hacia falta Docker. Encontro la via con uvicorn, pero buscandola.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "La seccion empieza diciendo que hay dos vias y cual no necesita Docker ni clave.",
        "verificacion": ("README.md", "Hay dos formas y conviene elegir"),
        "estado": "resuelta",
    },
    # --- Pasada 13: el mismo lector sobre lo corregido -------------
    {
        "id": "T-42",
        "pasada": 13,
        "momento": "comprobar de mas",
        "que_paso": "No se trabo en ninguna de las cinco tareas. "
        "Tuvo una duda menor al buscar por que se abstenia la segunda "
        "pregunta de practica: el aviso de que necesita otro archivo "
        "estaba 27 lineas mas abajo de donde se nombra la pregunta.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Dicho donde se nombra la pregunta, no solo donde "
        "se comprueba. Lo hice con un cartel que remitia mas abajo, y la "
        "pasada siguiente demostro que no bastaba: T-43 lo sustituye por "
        "el dato en la misma frase.",
        "verificacion": ("README.md", "se responde con otro archivo"),
        "estado": "resuelta",
    },
    # --- Pasada 14: el aviso estaba, el dato no -------------------
    {
        "id": "T-43",
        "pasada": 14,
        "momento": "comprobar de mas",
        "que_paso": "El aviso de la pasada anterior ya estaba junto "
        "al recorrido de practica, pero tuvo que seguir leyendo "
        "hasta los escenarios del bloque 41 para encontrar el "
        "nombre del archivo y la respuesta esperada.",
        "pregunto": False,
        "causa": "documentacion",
        "arreglo": "Mi arreglo anterior fue un cartel y no el dato: "
        "decia que el archivo estaba mas abajo en vez de nombrarlo. "
        "Ahora el nombre y la respuesta estan en la misma frase, y "
        "no hay nada que seguir leyendo.",
        "verificacion": ("README.md", "planifican cada 10 minutos"),
        "estado": "resuelta",
    },
]
