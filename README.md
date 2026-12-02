# Asistente de investigación

**Un prototipo para consultar fuentes elegidas por quien investiga y comprobar de dónde sale cada respuesta.**

---

## El problema que aborda

Al investigar un tema, los artículos, notas y tablas pueden terminar repartidos entre muchos archivos. Encontrar un dato lleva tiempo; después hay que volver al documento original para comprobarlo. Una IA también puede dar una respuesta convincente sin que esos archivos la respalden. Este proyecto acota la consulta al material seleccionado para el estudio y pone la fuente junto a la respuesta. Cuando no encuentra respaldo suficiente, debe decirlo. La cita permite revisar la afirmación, no garantiza por sí sola que sea correcta.

## Estado del proyecto

| Pieza | Qué funciona hoy | Qué falta integrar |
| --- | --- | --- |
| RAG del Gate 2 | Indexa diez fragmentos de un corpus fijo, busca en Chroma y consulta a Gemini con citas, filtro de inyección y registros por consulta. | Usar los archivos que carga el investigador. |
| API del Módulo 3 | Recibe TXT y Markdown, valida entradas y devuelve JSON con respuesta y fuente en dos consultas de práctica. | Indexar y recuperar el contenido general de esos archivos. |
| Docker | Empaqueta la API, responde en `/salud` y corre con un usuario sin privilegios. | Conservar el futuro índice en un volumen entre reinicios. |

Los diez fragmentos del Gate 2 incluyen cinco textos sobre este programa y cinco fichas inventadas para ensayar. Las fichas no son observaciones científicas. La API del Módulo 3 también trabaja con notas de prueba; por ahora guarda cada archivo en memoria y lo pierde al quitar el contenedor.

## Avance de las actividades

| Etapa | Qué quedó hecho | Dónde se comprueba |
| --- | --- | --- |
| Gate 2 | RAG con índice persistente, recuperación citada, registros por consulta, filtro de inyección y supervisión humana para acciones de riesgo. | [Ensayo y revisión del Gate 2](docs/entrega_gate2.md), [`servicio_rag.py`](servicio_rag.py), [`test_gate2.py`](test_gate2.py) |
| Bloques 33 y 34 | Problema, alcance de 30 horas, arquitectura prevista, criterios de aceptación y cinco hitos revisados. | [Ficha funcional](docs/ficha_diseno_funcional.md), [revisión del alcance](docs/revision_alcance.md), [`verificar_ficha_completa.py`](verificar_ficha_completa.py) |
| Bloque 35 | Primera API con carga de TXT y Markdown, consultas, modelos de entrada y salida y documentación en `/docs`. | [`servicio/main.py`](servicio/main.py), [`servicio/esquemas.py`](servicio/esquemas.py) |
| Bloque 36 | Validación de entradas y pruebas de las mismas rutas desde Python y desde un cliente HTTP externo. | [Registro de 16 casos](docs/registro_pruebas.md), [`casos.py`](casos.py), [`tests/test_api.py`](tests/test_api.py) |
| Bloque 37 | La imagen final `0.3` pasó las siete reglas del Dockerfile y las seis comprobaciones en ejecución. Dentro del contenedor pasaron los 16 casos HTTP. | [`Dockerfile`](Dockerfile), [`.dockerignore`](.dockerignore), [`verificar_dockerfile.py`](verificar_dockerfile.py), [`verificar_imagen.py`](verificar_imagen.py) |

La tabla reúne pruebas del prototipo en cada etapa. La imagen de Docker empaqueta la **API actual**; todavía no empaqueta el RAG con los archivos que carga una persona.

`requirements.txt` fija las librerías que necesita la API dentro del contenedor y `requirements-dev.txt` agrega las de prueba. Conservé las dependencias del RAG anterior en `requirements-gate2.txt` para poder instalarlo por separado.

---

## Arquitectura de la aplicación

El servicio separa la entrada HTTP de la lógica que responde. [`servicio/main.py`](servicio/main.py) recibe archivos y preguntas, valida las peticiones y devuelve JSON. [`servicio/logica.py`](servicio/logica.py) guarda los textos en memoria y busca los dos datos preparados para esta etapa. El contenedor ejecuta esas piezas sin incluir claves ni el índice del Gate 2.

![Dos recorridos actuales del prototipo: API con archivos en memoria y RAG del Gate 2 con corpus fijo; la conexión entre ambos está pendiente](docs/arquitectura_actual_readme.png)

El [diagrama en SVG](docs/arquitectura_actual_readme.svg) permite ampliar el esquema sin perder nitidez.

El RAG del Gate 2 corre por separado en [`servicio_rag.py`](servicio_rag.py). Allí están la indexación persistente, la recuperación de fragmentos, el filtro y la consulta a Gemini. El siguiente hito conectará ese recorrido con los archivos recibidos por FastAPI y usará un índice propio, separado del corpus del Gate 2. El [diagrama de la solución prevista](docs/diagrama_arquitectura.png) muestra esa integración completa; todavía no representa el estado de la API actual.

---

## Probar la API actual

Desde la raíz del repositorio, con Docker Desktop abierto y el puerto 8000 libre:

```powershell
docker build -t asistente-investigacion:0.3 .
docker run -d --name investigacion-demo -p 8000:8000 asistente-investigacion:0.3
curl.exe http://127.0.0.1:8000/salud
```

La última orden debe devolver `{"estado":"ok"}`. Ahora carga una nota de prueba y hazle una pregunta:

```powershell
curl.exe -F "archivo=@docs/datos_prueba/plan_transito.txt" http://127.0.0.1:8000/documentos
$cuerpo = @{ pregunta = "¿Cada cuánto se planifican las tomas?" } | ConvertTo-Json -Compress
Invoke-RestMethod -Uri "http://127.0.0.1:8000/consultas" -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($cuerpo))
```

La respuesta de esa prueba incluye el dato y el archivo donde aparece:

```json
{"respuesta":"Las tomas se planifican cada 10 minutos.","fuentes":["plan_transito.txt"]}
```

Al terminar, usa `docker stop investigacion-demo` y `docker rm investigacion-demo`. Esta versión guarda lo cargado en la memoria del contenedor: al quitarlo, también se pierden esos archivos. Para ver las rutas y los modelos de entrada y salida, abre `http://127.0.0.1:8000/docs` mientras esté encendido.

Para repetir la comprobación del Bloque 37, instala las dependencias de prueba en tu entorno virtual y ejecuta los dos verificadores desde la raíz:

```powershell
python -m pip install -r requirements-dev.txt
python verificar_dockerfile.py
docker build -t asistente-investigacion:0.3 .
python verificar_imagen.py asistente-investigacion:0.3
docker ps -a
```

El primero revisa siete reglas del Dockerfile. El segundo arranca un contenedor temporal en el puerto 8099, comprueba la ruta de salud, el usuario, los archivos incluidos, los 16 casos HTTP y el estado de salud de Docker. Al terminar, elimina ese contenedor. Si una comprobación falla, el script lo indica y termina con código de error.

La imagen final `0.3` pasó dos veces las seis comprobaciones y `docker ps -a` no mostró contenedores restantes. También probé una copia temporal del Dockerfile con `USER root`: falló la regla DF-4 y el script terminó con código 1. Con una imagen derivada que corría como root, el verificador de la imagen falló en IMG-3 aunque `/salud`, los 16 casos y el estado de salud seguían bien. Dio 5 de 6 y retiró el contenedor. El Dockerfile de trabajo quedó con `USER app`.

Después exporté los archivos preparados para Git a una carpeta nueva, sin `.env` ni entorno virtual. Desde esa copia, Docker construyó la imagen y `/salud` respondió 200. El contenedor se retiró al terminar. Queda la prueba en otro equipo con un clon del repositorio, como pide el último paso de la actividad.

## Pruebas y resultados

| Prueba | Resultado | Alcance de la medición |
| --- | --- | --- |
| [Casos HTTP de la API](docs/registro_pruebas.md) | 16 de 16 cumplidos | Rutas, validaciones, dos respuestas de práctica y casos sin información. |
| [Imagen de Docker](verificar_imagen.py) | 6 de 6 en la versión `0.3` | Salud, usuario, contenido de `/app`, los 16 casos HTTP y estado `healthy`. |
| [Recuperación del Gate 2](resultados_evaluacion.txt) | 14 de 14 preguntas con respuesta recuperaron su fragmento; precisión@3 de 0,311 y recall@3 de 1,000 | Corpus fijo de diez fragmentos. No mide archivos cargados por la API. |
| [Evaluación prevista para el Módulo 3](docs/datos_prueba/preguntas_evaluacion.md) | Pendiente | Diez preguntas sobre archivos cargados, una vez conectada la recuperación real. |

## Alcance de esta versión

1. Los archivos de entrada son TXT o Markdown preparados y revisados antes de cargarlos. La [guía de preparación](docs/guia_preparacion_fuentes.md) explica cómo separar artículos, notas y tablas pequeñas.
2. La carga directa de PDF, las tablas grandes con filtros y cálculos, y la combinación de datos numéricos con artículos quedan para otra etapa. Una tabla grande necesita conservar unidades, valores faltantes y filas concretas; dividirla en texto no resuelve eso.
3. El prototipo usa Gemini en el RAG del Gate 2. Para trabajar con material privado habrá que probar una versión donde modelo, embeddings e índice funcionen localmente, sin enviar ese material a una API externa.

La [ficha de diseño funcional](docs/ficha_diseno_funcional.md) reúne los requisitos, criterios de aceptación, arquitectura prevista y plan de construcción. Las secciones siguientes conservan las instrucciones y ensayos de los módulos anteriores.

---

## Base técnica: el RAG del Gate 2

Estas instrucciones son para Windows PowerShell. Probé las dependencias de `requirements-gate2.txt` con Python 3.14.7. Para instalar estas versiones, usa Python 3.12 o superior.

```powershell
git clone https://github.com/AstroCesar/asistente_investigacion.git
cd asistente_investigacion
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-gate2.txt
Copy-Item .env.example .env
notepad .env
```

Edita `.env` y reemplaza `tu_llave_aqui` por tu clave en `API_KEY`. `MODEL_NAME` trae el modelo usado en el proyecto. La clave no se imprime ni se sube a Git.

`verificar_entorno.py` detecta si dejaste la clave de ejemplo y cuenta los fragmentos guardados. Si aparece que falta el índice antes de indexar, está bien: todavía no lo creaste. El verificador no llama a Gemini; una clave inválida se detecta cuando el programa necesita llamar a la API para indexar o consultar.

En un clon nuevo, crea el índice una vez y luego abre el servicio:

```powershell
python indexar_corpus.py
python verificar_entorno.py
python servicio_rag.py "¿Qué hace el cliente si Gemini no responde?"
```

La primera orden usa Gemini para convertir los textos en vectores y guarda diez fragmentos en `vectorstore/`. Esa carpeta queda en tu equipo y Git no la sube. Si ya tenías los cinco textos anteriores, el indexador conserva esos registros y agrega las cinco fichas nuevas. Si vuelves a correrlo sin cambiar nada, no calcula otra vez los vectores guardados. Si editas un texto sin cambiar su lugar, o agregas uno al final, procesa los cambios. Si quitas un texto del corpus, el índice no lo borra por su cuenta. El servicio abre el índice que ya existe; en cada pregunta genera el vector de la consulta y le pide la respuesta a Gemini.

La respuesta debe traer una cita como `[1]` y una línea `Fuentes: [1] cliente_reintento.py`. El servicio aparta los fragmentos sospechosos o que no tienen fuente. Si no queda información confiable, o la respuesta viene sin una cita válida, lo dice en vez de inventar. En la consola aparecen eventos con un mismo `trace_id` para seguir cada consulta. Guardan cantidades, tiempos y tokens, pero no copian el texto de la pregunta ni de los documentos. El costo es una estimación con la tarifa que anoté el 25 de octubre de 2026, no una factura ni un precio que se actualice solo.

Para comprobar los cuatro criterios obligatorios sin gastar tokens:

```powershell
python -m pytest test_gate2.py -v
```

Las pruebas crean un índice temporal con embeddings simulados y borran solo una nota temporal del propio test. También puedes ejecutar `python ensayo_gate2.py` para ver el ensayo guiado, igualmente simulado. El borrado de una nota real es la acción de riesgo alto de este prototipo: el grafo se pausa con `interrupt()`, espera la decisión `s/n` en consola y se reanuda con `Command(resume=...)` antes de permitir el borrado. La matriz está en `matriz_riesgos.py` y las versiones de prompt en `registro_prompts.py`. No hicimos un despliegue a producción.

Para decidir si el RAG local usa la nueva versión del prompt, corre `python grafo_supervision.py`: muestra los dos textos, se detiene y espera que escribas `s` o `n`. Con `s`, guarda la huella aprobada en `prompt_activo.json` y la próxima consulta de `servicio_rag.py` usa ese texto. Con `n`, mantiene el texto que ya estuviera activo. El archivo de estado queda en tu equipo y está excluido de Git; en una instalación nueva se usa la versión anterior hasta que alguien apruebe la propuesta. Para probar las dos ramas sin cambiar tu estado local, usa `python grafo_supervision.py --ensayo`. Esto cambia el prompt del prototipo local, no despliega nada a producción.

Si quieres ver la supervisión y la consulta real en una sola corrida, usa `python servicio_rag.py --mostrar-supervision`. Primero se detiene y te pide `s` o `n`. Después hace la pregunta con el prompt que haya quedado activo y muestra su huella en `consulta_recibida`. Esta opción sí llama a Gemini. La consulta normal no pide aprobación porque no está cambiando el prompt. Si la versión propuesta ya estaba activa, responder `n` solo la deja como estaba: no vuelve a la versión anterior.

La evaluación de recuperación usa quince preguntas de este corpus. Se corre con `python evaluacion_recuperacion.py` y deja el resultado en `resultados_evaluacion.txt`. Mi decisión sobre personalización está en `decision_personalizacion.md`; el cálculo se puede repetir con `python decision.py`. Las mediciones reales de tiempo y tokens del Bloque 28 están en `registros_latencia_costo.jsonl`. `trazas_agente.jsonl` guarda los pasos del agente y las decisiones de aprobación sin guardar texto libre. El servicio muestra su propia traza en la consola. Conviene revisar juntos esos eventos y la respuesta al hacer la corrida final.

La corrida real y mi revisión de la rúbrica están en `docs/entrega_gate2.md`. Ahí distingo las mediciones reales de las pruebas simuladas y explico qué conserva cada registro.

También probé la instalación en carpetas nuevas, sin copiar `.env` ni el índice. Instalé las dependencias, corrí las pruebas e hice consultas reales a Gemini desde esas copias con una clave configurada en cada una. Después agregué `--mostrar-supervision`, probé `s` y `n`, y corrí la consulta real con esa opción. Dejé los resultados en `docs/entrega_gate2.md`.

## Del Gate 2 al servicio actual

El Gate 2 comprobó la indexación, la búsqueda, las citas y los controles sobre un corpus de práctica. La API del Módulo 3 suma la carga de archivos y las rutas HTTP. Conectar ambas partes permitirá consultar las fuentes seleccionadas para un estudio y comprobar cada respuesta contra esos archivos. Todavía falta probar esa unión con material de investigación y definir cómo mantenerlo actualizado.

## Primer módulo: consulta directa a Gemini (Windows, PowerShell)

Necesitas Python y Git instalados, y una clave de la API de Gemini.

```powershell
git clone https://github.com/AstroCesar/asistente_investigacion.git
cd asistente_investigacion
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-gate2.txt
Copy-Item .env.example .env
```

Si PowerShell bloquea `Activate.ps1` con un error `PSSecurityException`, ejecuta esto en la misma terminal y vuelve a activar el entorno:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
```

El cambio de política dura solo mientras esté abierta esa terminal.

Abre el archivo `.env` con el editor que uses (por ejemplo, con `notepad .env` desde PowerShell) y pon tu clave de Gemini en `API_KEY`, reemplazando `tu_llave_aqui`. La otra variable, `MODEL_NAME`, ya trae el modelo usado en las pruebas. Guarda el archivo y ejecuta:

```powershell
python main.py
```

Sin argumentos, `main.py` usa una pregunta de ejemplo. También puedes escribir una pregunta propia:

```powershell
python main.py "¿Qué es un exoplaneta?"
```

Deberías ver los tokens, un costo estimado y la respuesta de Gemini en la terminal. Si aparece un mensaje de error, revisa la clave, el acceso a internet y el nombre del modelo en `.env`.

`.env` y `.venv` son locales y están excluidos de Git. No subas tu clave al repositorio.

## Cómo está organizado

`main.py` es el archivo que se ejecuta para hacer una pregunta. Llama a `cliente.py`, que organiza la consulta completa. Por dentro usa `src/consumir_gemini.py` para preparar la petición, enviarla a Gemini y extraer el texto. Si hay un problema temporal, `cliente_reintento.py` espera y vuelve a intentar; una clave inválida no se reintenta.

Para ver los reintentos sin llamar a Gemini, puedes ejecutar `python cliente_reintento.py`. Esa prueba simulada falla dos veces y responde en el tercer intento.

En el mismo módulo está `calcular_costo()`. Ahora `cliente.py` la usa después de cada respuesta exitosa: muestra el costo estimado de esa consulta y el acumulado de la sesión. La estimación usa la tarifa de pago publicada para Gemini 3.5 Flash-Lite, [consultada el 25 de octubre de 2026](https://ai.google.dev/gemini-api/docs/pricing); no significa que se haya cobrado ese importe en el nivel gratuito. El acumulado vuelve a cero cada vez que cierras el programa.

También probé otros modelos antes de elegir Gemini. La comparación de precios por tokens, tiempos y calidad de las respuestas, junto con el motivo de la elección, está en [la decisión de arquitectura](docs/decision-arquitectura.md). Esa comparación es distinta del costo estimado que ahora aparece en cada consulta.

## Banco de prompts

Los cuatro prompts están en `prompts/banco.py`. El resultado de la prueba de consistencia está en `prompts/registro_resultados.json`. Para repetir las pruebas con tu propia clave:

```powershell
python -m prompts.test_consistencia
```

Ese último comando hace doce peticiones reales a Gemini y actualiza el registro de resultados.

## Pruebas del cliente

Para revisar los errores, reintentos y costos sin llamar a Gemini:

```powershell
python -m pytest test_cliente.py -v
```

Estas pruebas simulan las respuestas de la API y las esperas; no gastan tokens.

## Ensayo de instalación limpia

El 22 de octubre de 2026 cloné este repositorio desde GitHub en otra carpeta (`prueba-gate1`). Creé un entorno virtual nuevo, instalé las dependencias que hoy están en `requirements-gate2.txt` y configuré la clave en un `.env` local. El script recibió una respuesta de Gemini y terminó sin errores. También comprobé que Git solo registra `.env.example`, no la clave real.

Antes del ensayo faltaba este README. Lo agregué para que otra persona tenga los pasos sin depender de cómo tengo configurado mi computador.

Repetí la prueba en otro computador con Windows 10 y Python 3.13.15. El programa también recibió una respuesta de Gemini. Ahí PowerShell bloqueó la activación del entorno; usé el cambio temporal indicado arriba. No faltaron dependencias.

El 22 de octubre repetí el ensayo desde otro clon (`prueba-gate1-main`), esta vez ejecutando `python main.py`. Instalé las dependencias que hoy están en `requirements-gate2.txt`, configuré un `.env` local y recibí una respuesta de Gemini. Al revisar las instrucciones encontré que el comentario de `.env.example` mencionaba otros proveedores y que el README podía indicar más claramente dónde editar la clave. Aclaré ambos textos; no hubo que cambiar el código ni las dependencias.

Antes de entregar Gate 1, ejecuté de nuevo `python main.py` desde la carpeta principal. Recibí una respuesta de Gemini sobre la distancia al centro de la Vía Láctea y el programa terminó sin errores.
