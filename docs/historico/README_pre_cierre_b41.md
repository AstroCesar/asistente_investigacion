> **Documento histórico conservado.** Describe una copia de laboratorio anterior al cierre del Bloque 41, y la ruta que menciona no existe en un clon recién bajado. Sus comandos pertenecen a esa etapa, cuando la API de práctica y el RAG funcionaban por separado. El README principal del repositorio explica el estado actual.

# Laboratorio local de integración RAG

Esta es una copia experimental. El proyecto original y su historial se conservan en `../asistente_investigacion`. Las instrucciones y resultados de esta prueba están en [docs/integracion_rag.md](docs/integracion_rag.md).

---

# Asistente de investigación

Este repositorio reúne la API de práctica, una interfaz pequeña para probarla desde el navegador y el RAG del Gate 2. La API recibe TXT o Markdown y responde por HTTP; el RAG busca y cita información de un corpus fijo de diez fragmentos. Todavía funcionan por separado: cargar un archivo en la API no lo incorpora al RAG.

La idea del proyecto es que una persona pueda reunir las fuentes de un estudio, preguntar sobre ellas y volver al archivo que respalda cada dato. Para llegar ahí falta conectar la carga con la recuperación de fragmentos. La versión de hoy permite comprobar las rutas, las respuestas, los secretos y la conexión entre dos contenedores con datos de práctica.

[Qué hace hoy](#qué-hace-hoy-la-api) · [Arquitectura](#cómo-funciona) · [Cómo arrancar](#cómo-arrancar) · [Pruebas](#comprobaciones) · [Trabajo realizado](#registro-del-trabajo)

---

## Qué hace hoy la API

Se usa desde `curl`, `/docs` o la interfaz web de prueba; todavía no tiene un chat continuo. `POST /documentos` recibe un archivo `.txt` o `.md`, lo valida y lo guarda en la memoria del proceso. Devuelve el nombre del archivo, un identificador y `fragmentos_indexados: 0`. Ese cero importa: el contenido aún no entra a Chroma.

### Una respuesta de prueba

Con `docs/datos_prueba/plan_transito.txt` cargado, esta consulta:

```json
{"pregunta":"¿Cada cuánto se planifican las tomas?"}
```

devuelve:

```json
{"respuesta":"Las tomas se planifican cada 10 minutos.","fuentes":["plan_transito.txt"]}
```

La otra pregunta preparada para esta etapa consulta el filtro de la toma A2 en `registro_sesion.md`. Son dos casos de prueba, no una búsqueda general sobre cualquier paper. Si la pregunta o el archivo no contienen el dato en el formato previsto, la API responde que no tiene información suficiente y deja `fuentes` vacía. La fuente es el **nombre del archivo**, sin número de página ni pasaje: todavía hay que abrirlo para revisar la afirmación.

---

## Cómo funciona

`POST /documentos` recibe el archivo TXT o Markdown y guarda su texto solo en la memoria del programa. Si detienes o reinicias la API, tienes que cargarlo otra vez, aunque conserves el contenedor. `POST /consultas` usa ese texto para dos casos temporales de prueba, uno sobre el intervalo entre tomas y otro sobre el filtro de la toma A2. El RAG del Gate 2 funciona aparte con su propio corpus. Los archivos que cargas en la API no se agregan a ese índice.

![Esquema de carga en memoria, consultas de prueba y RAG del Gate 2 por separado](docs/vista_api_readme.png)

[Abrir el póster completo](docs/vista_api_poster.png)

`servicio/main.py` define las rutas y valida los campos de las peticiones. `servicio/logica.py` valida el archivo, guarda el texto por nombre y busca los dos datos de práctica cuando la pregunta coincide con uno de los casos previstos. Extrae el valor del texto cargado si aparece en el formato esperado; no tiene las respuestas escritas de antemano. `servicio/respaldo.py` decide qué modo atiende las consultas y `/salud` lo muestra. El archivo con el mismo nombre reemplaza al anterior. `GET /documentos/{documento_id}` devuelve los datos de una carga y `/docs` muestra las rutas.

`interfaz/main.py` muestra un campo para preguntar y pasa la consulta a la API por `http://api:8000`, el nombre que tiene dentro de la red de Compose. El navegador entra por el puerto 8080 de tu equipo; la API también queda accesible en el 8000 para cargar los archivos. La interfaz no carga archivos todavía. Si no cargaste uno por la API, la respuesta dirá que no hay información suficiente.

El contenedor lleva esta API y sus librerías. No lleva una clave de Gemini ni el índice del Gate 2.

---

## El RAG del Gate 2, por separado

`indexar_corpus.py` prepara diez fragmentos de prueba y guarda sus vectores en Chroma. `servicio_rag.py` recibe una pregunta por consola, busca en ese índice, filtra fragmentos sospechosos y consulta a Gemini. Solo entrega la respuesta si puede citar una fuente válida; también registra tiempos, tokens y eventos de la consulta. Esas piezas ya se probaron juntas sobre el corpus fijo, pero **no leen los archivos recibidos por `POST /documentos`**.

El próximo paso es indexar los archivos que cargue la persona en una colección propia y hacer que `/consultas` recupere fragmentos de esa colección. La [ficha funcional](docs/ficha_diseno_funcional.md) describe ese alcance y los criterios para comprobarlo. La carga directa de PDF, las tablas grandes con filtros y cálculos, y los modelos locales para material sensible quedan para etapas posteriores.

---

## Requisitos

Para levantar esta versión necesitas Docker Desktop con Compose (`docker compose version`), Git y los puertos 8000 y 8080 libres en tu equipo. En Windows puedes revisar cada puerto con `netstat -ano | findstr :8000` y `netstat -ano | findstr :8080`; `docker ps` muestra si lo ocupa un contenedor. Para ejecutar los verificadores necesitas Python 3.11 o superior y las dependencias de `requirements-dev.txt`. Los comandos siguientes se ejecutan desde la raíz del repositorio.

## Configuración

Después de clonar, copia `.env.example` como `.env` con `Copy-Item .env.example .env`. La variable `API_KEY` es la clave de Gemini y es secreta; cada persona obtiene la suya del servicio de Gemini y la guarda solo en su `.env` local. **Para probar esta API y la interfaz puede quedar vacía**, porque las dos preguntas actuales no llaman al modelo. `ENTORNO` indica el entorno; para este ensayo usa `desarrollo`. `MODEL_NAME` nombra el modelo que utiliza el RAG del Gate 2 cuando se ejecuta por separado; Compose no lo necesita para esta API de práctica. `.env` está excluido de Git y de las imágenes.

`MODELO=simulado` mantiene la respuesta de práctica habitual. `MODELO=real` pide el cliente de Gemini, que todavía no está conectado a esta API: sin respaldo, `/salud` y las consultas responden 503. `PERMITIR_RESPALDO=1` permite usar las reglas de práctica como reemplazo **solo si también pediste `MODELO=real`**. `/salud` muestra `modelo_activo: respaldo` en ese caso. Por omisión el permiso vale `0`. La [condición para retirar el respaldo](docs/respaldos.md) queda documentada aparte.

## Cómo arrancar

Estas instrucciones son para una copia nueva del repositorio en Windows PowerShell. Necesitas Docker Desktop activo y los puertos 8000 y 8080 libres. En un clon limpio, prepara la configuración sin clave:

```powershell
git clone https://github.com/AstroCesar/asistente_investigacion.git
cd asistente_investigacion
Copy-Item .env.example .env
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
```

Deja `API_KEY` vacía para esta prueba; la API funciona sin Gemini. `ENTORNO` vale `desarrollo` en el ejemplo. Si tu terminal ya tiene `API_KEY` definida, Compose puede tomarla por encima del archivo. Para un ensayo sin usar esa clave en esta carpeta de trabajo, corre `python verificar_stack.py` desde el entorno virtual: ese script usa la plantilla vacía y no pasa la clave del equipo. No ejecutes `docker compose config` sin `--quiet`, porque mostraría cualquier valor resuelto.

Compose construye dos imágenes: una desde la raíz para `api` y otra desde `interfaz/`, que tiene su propio Dockerfile y su propio `requirements.txt`. Espera a que la API esté sana antes de arrancar la interfaz. En `docker compose ps` deben aparecer `api` e `interfaz` como `healthy`.

La API queda en `http://127.0.0.1:8000` y su documentación en `http://127.0.0.1:8000/docs`. La interfaz web queda en `http://127.0.0.1:8080`. Esos son puertos de tu equipo; entre los contenedores se usa `http://api:8000`.

## Cómo comprobar que funciona

`docker compose ps` debe mostrar `api` e `interfaz` como `healthy`. Abre `http://127.0.0.1:8000/docs` para ver las rutas de la API y `http://127.0.0.1:8080` para probar la interfaz. Primero carga el TXT en la API; después pregunta por la interfaz:

```powershell
curl.exe http://127.0.0.1:8080/salud
curl.exe -F "archivo=@docs/datos_prueba/plan_transito.txt" http://127.0.0.1:8000/documentos
$pregunta = [uri]::EscapeDataString("¿Cada cuánto se planifican las tomas?")
Invoke-RestMethod "http://127.0.0.1:8080/preguntar?texto=$pregunta"
curl.exe -i "http://127.0.0.1:8080/preguntar?texto=a"
```

La respuesta válida debe mencionar `cada 10 minutos` y citar `plan_transito.txt`. La pregunta de una letra debe conservar el estado 422 de la API. También puedes abrir `http://127.0.0.1:8080` en el navegador. Esta pantalla usa una dirección GET para las preguntas de práctica, que queda en los registros de acceso; no pongas material privado ahí.

Hay un segundo caso de práctica con la tabla de `registro_sesion.md`. Cárgala y pregunta con esta redacción:

```powershell
curl.exe -F "archivo=@docs/datos_prueba/registro_sesion.md" http://127.0.0.1:8000/documentos
$preguntaA2 = [uri]::EscapeDataString("¿Qué filtro figura en la toma A2?")
Invoke-RestMethod "http://127.0.0.1:8080/preguntar?texto=$preguntaA2"
```

Debe responder `El filtro de la toma A2 es rojo.` y citar `registro_sesion.md`. Esta API de práctica reconoce solo las dos preguntas indicadas aquí. Si cambias la redacción, puede decir que no tiene información suficiente; aún no es la consulta libre del RAG.

Para pasar todas las pruebas, apaga primero los servicios que acabas de abrir. `verificar_stack.py` usa esos mismos puertos y necesita encontrarlos libres. Desde la raíz del repositorio, con Docker Desktop abierto, ejecuta:

```powershell
docker compose down
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
docker compose build
python buscar_secretos.py asistente-investigacion/api:0.4
python buscar_secretos.py asistente-investigacion/interfaz:0.1
python verificar_stack.py
python ensayo_red_compose.py
python verificar_entrega.py
```

Los dos Dockerfiles deben dar 7 de 7 y el control de secretos, 5 de 5 para cada imagen. `verificar_stack.py` levanta los servicios, prueba una respuesta con cita, la pregunta inválida y los 16 casos HTTP; después los apaga, incluso si algo falla. Debe terminar con 7 de 7. `ensayo_red_compose.py` prueba dos errores que ya vimos: si la interfaz usa `localhost`, se llama a sí misma y recibe 404; si se detiene la API, devuelve 502. Ese ensayo debe dar 2 de 2 y también deja todo apagado.

`verificar_entrega.py` revisa siete puntos. La [verificación cruzada](docs/verificacion_cruzada.md) registra la prueba de un colega sobre el commit `0522dbd`, los cambios que salieron de sus hallazgos y una segunda prueba suya desde un clon de `c428bf4`. El autor también probó ese commit desde otro clon. En ambos recorridos, `verificar_entrega.py` dio 7 de 7. El verificador revisa que el registro exista y esté completo; el resultado de los scripts se acompaña aquí con la revisión de otra persona.

El [estado del Bloque 41](docs/estado_b41.md) reúne las comprobaciones del registro y lo que queda pendiente. `python verificar_registro.py` revisa las seis reglas sin levantar Docker. El registro actual es preliminar: la ejecución sigue en 11 de 14 escenarios y el código tiene cambios locales. Para cerrar esta actividad deben pasar los escenarios, la ejecución debe dar 5 de 5 y el registro, 6 de 6.

## Cómo detener

Si dejaste los servicios abiertos después de la prueba manual, apágalos con:

```powershell
docker compose down
```

## Problemas frecuentes

- Si Compose dice que el puerto 8000 o 8080 está ocupado, detén el proceso que lo usa y repite `docker compose up -d --build --wait`.
- Si la interfaz devuelve 502, comprueba `docker compose ps` y `docker compose logs api`. Dentro de Compose la interfaz llama a `http://api:8000`; `localhost` apuntaría al propio contenedor.
- Si la consulta devuelve fuentes vacías, comprueba que cargaste el TXT después del último arranque. La carga vive solo en memoria.
- Si `MODELO=real` deja la API `unhealthy`, el cliente real aún no está conectado. `/salud` explica el motivo y las consultas responden 503. Para ensayar el resto del recorrido puedes definir también `PERMITIR_RESPALDO=1`; `/salud` debe decir `modelo_activo: respaldo`. Retira ambas variables para volver al modo normal.
- Si `verificar_entrega.py` informa archivos faltantes, revisa `git status --short`: los archivos nuevos que todavía aparecen con `??` no estarán en un clon remoto.
- Si Git muestra `Filename too long` al clonar en Windows, prueba con una ruta corta para el clon. En la revisión cruzada funcionó al cambiar de carpeta.

---

## Probar la API con Docker

Desde la raíz del repositorio, con Docker Desktop abierto y el puerto 8000 libre. Aquí se construye la API sola con la etiqueta `asistente-investigacion:0.4`. Compose construye esa misma API con otra etiqueta, `asistente-investigacion/api:0.4`, además de la interfaz. Son dos formas de probarla; usa la etiqueta de Compose cuando revises sus dos imágenes juntas.

```powershell
docker build -t asistente-investigacion:0.4 .
docker run -d --name investigacion-demo -p 8000:8000 asistente-investigacion:0.4
Start-Sleep -Seconds 5
curl.exe http://127.0.0.1:8000/salud
```

La última orden debe incluir `"estado":"ok"`, `"modelo_activo":"simulado"` y `"modelo":"sin clave"`. La API de esta etapa arranca sin clave porque sus dos respuestas de práctica no llaman a Gemini. `modelo: configurado` solo indica que recibió una variable `API_KEY`; no comprueba si esa clave funciona. Para repetir la consulta de arriba desde PowerShell:

```powershell
curl.exe -F "archivo=@docs/datos_prueba/plan_transito.txt" http://127.0.0.1:8000/documentos
$cuerpo = @{ pregunta = "¿Cada cuánto se planifican las tomas?" } | ConvertTo-Json -Compress
Invoke-RestMethod -Uri "http://127.0.0.1:8000/consultas" -Method Post -ContentType "application/json; charset=utf-8" -Body ([Text.Encoding]::UTF8.GetBytes($cuerpo))
```

Para terminar, ejecuta `docker stop investigacion-demo` y `docker rm investigacion-demo`. Si vuelves a arrancar la API tendrás que cargar los archivos otra vez. La [guía de preparación](docs/guia_preparacion_fuentes.md) explica cómo organizar artículos, notas y tablas pequeñas en TXT o Markdown. Hoy la API los acepta como archivos de texto, aunque solo responde las dos preguntas de práctica.

La imagen instala únicamente las dependencias de `requirements.txt`. `requirements-dev.txt` agrega pytest y las librerías necesarias para probar las piezas del RAG sin llamar al modelo. El conjunto completo del Gate 2 sigue en `requirements-gate2.txt`.

### Configuración y claves

La API puede arrancar sin `API_KEY` en el modo habitual `simulado`. En ese caso, `/salud` responde `modelo: sin clave` y `modelo_activo: simulado`; las dos consultas de práctica siguen funcionando. Si recibe la variable al arrancar, responde `modelo: configurado`. Eso confirma que la variable llegó, no que la clave sea válida. `ENTORNO` identifica el entorno y, si no se define, vale `desarrollo`.

El nombre `API_KEY` es el mismo que ya usa el RAG del Gate 2. `.env.example` muestra los campos y deja la clave vacía. El archivo `.env` queda en cada equipo y está excluido tanto de Git como de la imagen. La imagen se construye sin claves y se le pasan al contenedor cuando arranca. Para probar este paso basta una clave falsa en un archivo temporal, sin tocar tu `.env` real:

```powershell
docker build -t asistente-investigacion:0.4 .
docker run -d --rm --name investigacion-b38 -p 8098:8000 asistente-investigacion:0.4
Start-Sleep -Seconds 5
curl.exe http://127.0.0.1:8098/salud
docker stop investigacion-b38

$archivoPrueba = New-TemporaryFile
$nombreClave = 'API_KEY'
Set-Content -LiteralPath $archivoPrueba.FullName -Value ($nombreClave + '=clave-falsa-b38'), 'ENTORNO=prueba'
docker run -d --rm --name investigacion-b38 -p 8098:8000 --env-file $archivoPrueba.FullName asistente-investigacion:0.4
Start-Sleep -Seconds 5
curl.exe http://127.0.0.1:8098/salud
docker stop investigacion-b38
Remove-Item -LiteralPath $archivoPrueba.FullName

python buscar_secretos.py asistente-investigacion:0.4
```

La primera consulta de salud debe decir `sin clave` y la segunda `configurado`, sin mostrar el valor. También probé `-e` con una clave falsa escrita en la orden: funciona, pero esa forma deja el valor en el historial de la terminal. Con una clave real usa el archivo local. La variante `-e API_KEY` toma la variable de la terminal que ejecuta Docker, si existe; no la uso en el ensayo porque podría pasar una clave real sin querer.

Con la clave falsa, revisé `docker logs` y hubo cero líneas con ese valor. El verificador revisa los archivos del repositorio, las reglas de Git, el ejemplo de configuración y la imagen, incluidos posibles `.env` copiados dentro de `/app`. Para completar la prueba hay que verlo terminar con `5 de 5 comprobaciones cumplidas`.

---

## Comprobaciones

| Qué se probó | Resultado | Alcance |
| --- | --- | --- |
| [Casos HTTP de la API](docs/registro_pruebas.md) | 16 de 16 | Rutas, validaciones, respuestas de práctica y falta de información. |
| [Dockerfile](verificar_dockerfile.py) | 7 de 7 | Base, orden de capas, usuario, archivos excluidos y salud. |
| [Imagen en ejecución](verificar_imagen.py) | 6 de 6 | `/salud`, usuario 10001, contenido de `/app`, 16 casos y estado `healthy`. |
| [Secretos](buscar_secretos.py) | 5 de 5 | Archivos, Git, ejemplo de variables e imagen `0.4`; se probó un fallo con valores falsos y la exclusión de un `.env` anidado. |
| [Compose](verificar_stack.py) | 7 de 7 | Dos servicios sanos, carga, respuesta citada, 16 casos HTTP y apagado limpio. |
| [Red entre servicios](ensayo_red_compose.py) | 2 de 2 | Dirección `localhost` equivocada y API detenida. |
| [Pruebas parciales del bloque 39](docs/pruebas_parciales.md) | 5 de 5; 38 pruebas | Nueve componentes, contratos y nueve defectos detectados en copias. Sin red ni claves reales. |
| [Recuperación del Gate 2](resultados_evaluacion.txt) | Precisión@3: 0,311; recall@3: 1,000 | Quince preguntas sobre el corpus fijo. No mide los archivos cargados por la API. |

Para repetir los dos verificadores de Docker con el entorno virtual activo:

```powershell
python -m pip install -r requirements-dev.txt
python verificar_dockerfile.py
python verificar_imagen.py asistente-investigacion:0.4
docker ps -a
```

Para repetir las pruebas parciales del bloque 39, con el entorno virtual activo:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest tests/parciales -q
python verificar_parciales.py
```

El último comando debe terminar con `5 de 5 comprobaciones cumplidas`. En el [plan](docs/pruebas_parciales.md) están los nueve cambios que se introdujeron en copias para comprobar que cada prueba detecta un fallo.

La imagen `0.3` pasó las seis comprobaciones dos veces y el verificador retiró su contenedor temporal. Probé además una variante con `USER root`: el verificador del Dockerfile falló en DF-4 y el de la imagen en IMG-3. Desde una carpeta limpia exportada de los archivos preparados para Git, Docker también construyó la imagen y `/salud` respondió 200. Con los cambios del Bloque 38, la imagen `0.4` pasó otra vez las seis comprobaciones y la revisión de secretos dio 5 de 5. La API respondió sin clave y con una clave falsa pasada al arrancar. Una imagen de ensayo con esa clave falsa dentro falló en SEC-5, como debía, y la retiré. Falta que otra persona repita la construcción desde un clon en su equipo.

---

## Registro del trabajo

| Etapa | Qué se construyó | Evidencia |
| --- | --- | --- |
| Gate 2 | RAG con Chroma, Gemini, citas, registros, filtro de inyección y supervisión humana de acciones de riesgo. | [Entrega y ensayo](docs/entrega_gate2.md), [`servicio_rag.py`](servicio_rag.py), [`test_gate2.py`](test_gate2.py) |
| Bloques 33 y 34 | Problema, alcance de 30 horas, arquitectura prevista, criterios y hitos. | [Ficha funcional](docs/ficha_diseno_funcional.md), [revisión del alcance](docs/revision_alcance.md) |
| Bloques 35 y 36 | API, validaciones y casos probados desde dentro y fuera del servicio. | [`servicio/main.py`](servicio/main.py), [`tests/test_api.py`](tests/test_api.py), [registro de pruebas](docs/registro_pruebas.md) |
| Bloque 37 | Imagen Docker de la API actual, prueba positiva y prueba con un fallo deliberado. | [`Dockerfile`](Dockerfile), [`verificar_dockerfile.py`](verificar_dockerfile.py), [`verificar_imagen.py`](verificar_imagen.py) |
| Bloque 38 | Configuración sin claves en la imagen, dos servicios con Compose y ensayo de la conexión entre ellos. Un colega revisó el despliegue y sus hallazgos quedaron registrados. | [`compose.yaml`](compose.yaml), [`verificar_stack.py`](verificar_stack.py), [`buscar_secretos.py`](buscar_secretos.py), [revisión](docs/verificacion_cruzada.md) |
| Bloque 39 | Pruebas aisladas de la API de práctica y de componentes reutilizables del RAG; cada defecto se comprobó en una copia. | [Plan y resultados](docs/pruebas_parciales.md), [`verificar_parciales.py`](verificar_parciales.py), [`verificar_defectos.py`](verificar_defectos.py) |

Las secciones siguientes conservan las instrucciones y ensayos de los módulos anteriores.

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

Edita `.env` y escribe tu clave en el campo vacío `API_KEY`. `MODEL_NAME` trae el modelo usado en el proyecto. La clave no se imprime ni se sube a Git.

`verificar_entorno.py` detecta si falta la clave y cuenta los fragmentos guardados. Si aparece que falta el índice antes de indexar, está bien: todavía no lo creaste. El verificador no llama a Gemini; una clave inválida se detecta cuando el programa necesita llamar a la API para indexar o consultar.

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

Abre el archivo `.env` con el editor que uses (por ejemplo, con `notepad .env` desde PowerShell) y pon tu clave de Gemini en el campo vacío `API_KEY`. La otra variable, `MODEL_NAME`, ya trae el modelo usado en las pruebas. Guarda el archivo y ejecuta:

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
