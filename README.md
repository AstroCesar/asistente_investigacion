# Asistente de investigación

Este prototipo permite consultar un conjunto propio de artículos y tablas, comparar resultados y volver al archivo que respalda una respuesta. Recibe fuentes preparadas en TXT o Markdown y conserva un catálogo persistente para seguir consultándolo después de cerrar la aplicación.

Está pensado para investigadores y estudiantes que trabajan con bibliografía acotada. El catálogo de ejemplo contiene tres artículos sobre cúmulos globulares y una tabla. Las respuestas incluyen fuentes y extractos para revisarlas: todavía pueden omitir datos o interpretar mal una conclusión, por lo que no sustituyen la lectura del trabajo original.

[Qué hace](#qué-hace-hoy) · [Arquitectura](#arquitectura-de-la-aplicación) · [Puesta en marcha](#requisitos) · [Cargar fuentes](#preparar-y-cargar-el-catálogo) · [Pruebas](#comprobaciones-y-estado-de-la-entrega) · [Avances del curso](#registro-del-trabajo) · [Documentación](#documentación-y-antecedentes)

**Estado — 12 de diciembre de 2026:** entrego el Bloque 43, la matriz de riesgos con evidencia que se ejecuta y su verificador. Lo de antes sigue donde estaba: el resultado medido del Bloque 41 y sus límites, en el [registro de ejecución](docs/registro_ejecucion.md); los ensayos del componente, en [su informe](docs/revision_evidencia.md).

---

## Dónde está cada archivo que pide la entrega

El curso enseña con un proyecto de ejemplo, un asistente de manuales, y el mío es otro: un RAG sobre artículos de astronomía con dos modos de funcionamiento. Por eso algunos archivos del enunciado no existen aquí con ese nombre. Digo dónde está cada cosa para que nadie los busque en vano.

La diferencia de fondo es esa segunda vía. El ejemplo tiene una sola cadena de respuesta; yo tengo dos caminos, y la comprobación de fundamentación no los trata igual, porque no hacen lo mismo: la comprobación de fundamentación los alcanza a los dos, porque quien la aplica es la ruta HTTP: `_con_respaldo` (servicio/main.py:155) la pasa a todo lo que sale por `/consultas`, venga de un modelo o no. Lo que cambia entre los dos caminos es la puerta de dentro, no la de salida. Los dos caminos son: el modo real, que consulta mis artículos con el modelo, y el modo de práctica, que responde con reglas fijas y permite correr las pruebas y los verificadores sin clave de API. Las consolas que consultan el modelo sí la necesitan, como es de esperar. Cada camino es una salida hacia el usuario, así que los dos pasan por `servicio/cadena.py`: si la comprobación estuviera en uno solo, el otro quedaría abierto.

Con una precisión que me importa, porque la comprobé contándola: por `servicio/cadena.py` pasa **todo lo que escribe el modelo**. Sus tres puntos de generación están los tres envueltos en `presentar_respuesta`, que es donde vive la puerta del modo real: `consultar_inventario` (servicio/rag.py:805), `consultar` (servicio/rag.py:1003) y `consultar` de la ruta de estructura (servicio/consultas_estructura.py:124). Lo que no pasa por `presentar_respuesta`, la puerta de dentro, son dos ramas que no llaman al modelo y arman la respuesta a mano desde los datos del documento, aunque sí crucen la comprobación de la salida: la rama mecánica de `consultar_inventario` (servicio/rag.py:820) y la de `consultar` en la ruta de estructura (servicio/consultas_estructura.py:113). No inventan, porque no hay modelo que invente, pero reproducen lo que pedí en la pregunta. Las dos están declaradas como límites en R-06 y R-11 de mi matriz, con el arreglo de fondo anotado para después de la entrega.

| El enunciado pide | En mi proyecto está en |
|---|---|
| `servicio/cadena.py`, con la comprobación de fundamentación activa en la salida | [`servicio/cadena.py`](servicio/cadena.py): la puerta por la que pasan las dos salidas antes de entregar nada. Las reglas que decide están en [`servicio/fundamentacion.py`](servicio/fundamentacion.py), y la llaman `presentar_respuesta` en el modo real (servicio/rag.py:263) y `_con_respaldo` en el de práctica (servicio/main.py:177) |
| `riesgos.py` | [`riesgos.py`](riesgos.py), con once riesgos |
| `docs/matriz_riesgos.md` | [`docs/matriz_riesgos.md`](docs/matriz_riesgos.md), que genera `python riesgos.py --escribir` |
| `docs/registro_alucinaciones.md` | [`docs/registro_alucinaciones.md`](docs/registro_alucinaciones.md), que genera `python registrar_alucinaciones.py --escribir` |
| `verificar_riesgos.py` | [`verificar_riesgos.py`](verificar_riesgos.py), seis reglas y veintitrés evidencias que se ejecutan |

El ejemplo del curso nombra además `estado_envio`, diagnostico.py y un módulo contratos.py, que tampoco son archivos de esta arquitectura. Lo dejé anotado en su momento en [las pruebas parciales](docs/pruebas_parciales.md).

Y un aviso para que nadie abra el archivo equivocado: en la raíz hay un [`matriz_riesgos.py`](matriz_riesgos.py) de 101 líneas que es de un bloque anterior, con una matriz mucho más sencilla. **La de esta entrega es [`riesgos.py`](riesgos.py)**, de casi 500. Conservo la vieja porque es la evidencia de aquel bloque, no porque siga en uso.

Para comprobarlo sin leer una línea de código y sin clave de API. Son tres scripts de Python que importan `fastapi`, así que antes necesitas el entorno de desarrollo: los pasos están en [Instalación para desarrollo](#instalación-para-desarrollo). Después, desde la raíz:

```bash
python verificar_riesgos.py        # 6 de 6, ejecutando las 23 evidencias
python registrar_alucinaciones.py  # 3 de 5 detectadas; las otras dos, declaradas
python verificar_mitigaciones.py   # 19 de 19, con 4 limitaciones declaradas
```

---

## Qué problema aborda

Consultar varios papers y una tabla suele exigir volver a buscar el mismo objeto, medida o explicación en archivos distintos. También es fácil confundir muestras, métodos o incertidumbres. Una respuesta generada puede mezclar esos resultados o completar un dato que la fuente no da.

El asistente acota la consulta a las fuentes del estudio y muestra qué archivos y pasajes usó. La persona puede revisar la respuesta contra su material. Este recorrido ayuda a localizar evidencia, pero no elimina las omisiones ni garantiza que el modelo interprete bien cada conclusión.

---

## Qué hace hoy

- **Carga fuentes propias:** recibe un TXT o Markdown por solicitud, prepara sus fragmentos y estructura, y conserva la versión activa en el catálogo elegido.
- **Recibe preguntas naturales:** Gemini prepara la búsqueda; no se limita a las dos preguntas fijas de la API de práctica anterior. Los errores de escritura pueden interpretarse, aunque no se garantiza cualquier redacción.
- **Consulta texto y estructura:** combina búsqueda semántica y por palabras con metadatos, secciones, bibliografía y tablas reconocidas.
- **Cuenta cuando hay estructura suficiente:** los conteos identificados, como entradas bibliográficas, se calculan localmente. Un fragmento no equivale a un artículo.
- **Devuelve evidencia:** la respuesta incluye texto, fuentes y extractos o datos de estructura local para contrastarla. Puede abstenerse o informar un fallo del proveedor.
- **Conserva el estudio:** al volver a arrancar con el mismo nombre de catálogo y volumen, los documentos siguen disponibles.

La salida HTTP contiene `respuesta`, `fuentes` y, en modo real, `evidencias`; en modo de práctica ese campo no aparece, porque no interviene ningún modelo que seleccione pasajes. Una evidencia literal conserva el pasaje; una evidencia de estructura local identifica el conteo, la sección y la versión del archivo. La [revisión del lector](docs/mejora_estructura.md) y el [diagnóstico de consultas](docs/diagnostico_consultas.md) explican esa diferencia.

---

## Arquitectura de la aplicación

![Arquitectura del RAG integrado: carga de fuentes, catálogo persistente y consulta con evidencia](docs/arquitectura_rag_actual.png)

[Abrir el esquema completo](docs/arquitectura_rag_actual.png) · [Versión vectorial editable](docs/arquitectura_rag_actual.svg)

La fila de **carga** prepara los documentos una vez y actualiza el catálogo. La fila de **consulta** usa ese mismo catálogo para buscar lo que necesita cada pregunta. La conexión entre ambas representa el catálogo persistente que usa la consulta.

En Docker Compose hay dos servicios propios: `interfaz` y `api`. Chroma se ejecuta dentro de la API y conserva el índice y la estructura de los archivos en su volumen. El proveedor de Google recibe las solicitudes de embeddings y del modelo.

| Pieza | Qué hace |
|---|---|
| Interfaz web | Recibe la pregunta y muestra la respuesta, sus fuentes y la evidencia. |
| API con FastAPI | Recibe documentos, valida consultas y coordina el recorrido. |
| Lector de documentos | Reconoce metadatos, secciones, bibliografía y tablas cuando su formato lo permite; conserva su relación con la versión activa. |
| Chroma | Conserva fragmentos y sus representaciones numéricas para buscar en el catálogo elegido. |
| Gemini | Prepara la búsqueda y redacta cuando la operación lo requiere, a partir de la evidencia recuperada. Los conteos locales no los calcula el modelo. |
| Revisión de evidencia | Comprueba por separado cada parte de la pregunta antes de redactar. La aplicación valida las referencias y se abstiene si ninguna parte tiene respaldo. [Contrato y pruebas](docs/revision_evidencia.md). |

**Carga:** archivo revisado → estructura y fragmentos → embeddings → catálogo persistente.

**Consulta:** pregunta natural → plan → operación local o recuperación de pasajes → revisión del respaldo cuando se necesita generar texto → respuesta con fuentes y extractos.

La API integrada usa el SDK de Google y Chroma. Los ejercicios previos con LangChain y LangGraph se conservan en el RAG y la supervisión del Gate 2; su contribución y sus archivos están en el registro del trabajo. La supervisión de esos ejercicios sigue documentada en el Gate 2.

Esta versión usa `gemini-3.5-flash-lite`. Conserva la selección de evidencia por aspectos y las aclaraciones de la respuesta. La ampliación experimental de párrafos está desactivada. Los ensayos posteriores de respuesta por partes y citas por pasaje, y el selector experimental de modelos, quedan fuera de esta entrega.

---

## Requisitos

- Docker con Compose: comprueba `docker compose version`.
- Puertos **8000** y **8080** libres. En PowerShell: `Get-NetTCPConnection -LocalPort 8000,8080 -State Listen -ErrorAction SilentlyContinue`.
- Una clave de Gemini con conexión y cuota para generación y embeddings. El modo real requiere esa clave.
- Para los verificadores locales: Python 3.11 o superior y `requirements-dev.txt`.

Los comandos parten de la raíz del repositorio. Los ejemplos usan PowerShell; en Bash puedes copiar el ejemplo con `cp .env.example .env` y activar el entorno con `source .venv/bin/activate`.

---

## Instalación para desarrollo

Solo hace falta para ejecutar las pruebas y los verificadores locales. Para usar la aplicación con Docker no hace falta. Desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

En Bash la activación es `source .venv/bin/activate`.

Si PowerShell contesta que la ejecución de scripts está deshabilitada, no hace falta pelearse con la política del sistema: sáltate la activación y usa `.\.venv\Scripts\python.exe` en lugar de `python` en todos los comandos siguientes.

El archivo es [requirements-dev.txt](requirements-dev.txt) y no [requirements.txt](requirements.txt): el primero es el único que trae pytest. La imagen de la API instala [requirements-rag.txt](requirements-rag.txt), que es otro y no se usa aquí.

---

## Configuración

Si todavía no tienes `.env`, crea tu copia local:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Completa la clave en tu equipo y conserva un `.env` existente. Obtén tu clave personal en [Google AI Studio](https://aistudio.google.com/apikey). No se incluye en Git ni en la imagen.

El ejemplo viene con `MODELO=real`, que es como se entrega. **Si no tienes clave y solo quieres ver la aplicación funcionando, cambia esa línea a `MODELO=simulado` en tu `.env`:** responde con las reglas fijas de práctica, sin consultar a Gemini. Las pruebas y los verificadores locales no necesitan clave ni ese cambio.

| Variable | Qué significa |
|---|---|
| `API_KEY` (secreto) | Secreto del proveedor. Obligatorio en modo real; no lo escribas en respuestas, capturas o documentación. |
| `MODEL_NAME` (configuración) | Modelo de preparación de búsquedas y selección de tablas: `gemini-3.5-flash-lite`. |
| `MODEL_RESPUESTA` (configuración) | Modelo que redacta: `gemini-3.5-flash-lite` en esta entrega. |
| `EMBEDDING_MODEL` (configuración) | Modelo que calcula los vectores del índice: `gemini-embedding-001` por omisión ([servicio/rag.py:420](servicio/rag.py)). Cambiarlo no basta con reiniciar: los vectores guardados son de la receta anterior y hay que preparar el índice de nuevo. |
| `MODELO` (configuración) | `real` conecta el catálogo a Gemini; `simulado` conserva las reglas de práctica del curso. |
| `PERMITIR_RESPALDO` (configuración) | `0` en esta entrega. `1` permite el sustituto de práctica si el cliente solicitado no puede iniciarse. No oculta errores posteriores del proveedor. |
| `ENTORNO` (configuración) | Configuración de entorno: `desarrollo` por omisión. |
| `RAG_CATALOGO` (configuración) | Catálogo activo; inicialmente `cumulos-prototipo`. El mismo nombre y volumen permiten volver a abrirlo. |
| `RAG_COMPARACION_ASPECTOS` (configuración) | `1` conserva la selección de pasajes por aspectos para comparaciones. |
| `RAG_CONTEXTO_PARRAFOS` (configuración) | Mantener `0`: el ensayo con párrafos ampliados no se adoptó. |
| `RAG_VERIFICAR_EVIDENCIA` (configuración) | `1` revisa el respaldo antes de redactar; `0` permite volver al recorrido anterior. Usa `MODEL_NAME` y puede añadir una solicitud al proveedor. |
| `TRAZAS_HABILITADAS` (configuración) | Compose la deja en `0`: encendida, la traza guarda la pregunta entera en la ruta real, y solo su longitud en la de práctica (servicio/trazas.py:82). Por eso se enciende a propósito. En PowerShell, `$env:TRAZAS_HABILITADAS = '1'` antes de `docker compose up` cuando necesites el diagnóstico de cada consulta. No añade llamadas al modelo. |
| `TRAZAS_DIRECTORIO` (configuración) | Directorio de trazas en el volumen: `/datos_rag/trazas`. |
| `RAG_DIRECTORIO` (configuración) | Directorio del índice persistente: `/datos_rag`, configurado en Compose. |
| `RAG_HABILITADO` (configuración) | Enciende la ruta integrada. Si no se define vale `0` ([servicio/respaldo.py:31](servicio/respaldo.py)) y el modo real contesta 503 diciendo que el cliente de Gemini no está conectado. Compose la fija en `1`; arrancando a mano hay que ponerla en la propia ventana con `$env:RAG_HABILITADO = '1'`, porque uvicorn no lee el `.env`. El modo activo sigue dependiendo de `MODELO`. |
| `API_URL` (configuración) | Direccion de la API que usa la interfaz: `http://api:8000` dentro de la red de Compose (interfaz/main.py:12). Solo la lee el servicio de interfaz; cambiala si publicas la API en otra direccion. |
| `ESCENARIOS_PAUSA_SEGUNDOS` (configuración) | Variable de la terminal para los verificadores del curso. El ejemplo usa veinte segundos entre consultas para espaciar las solicitudes; no forma parte de la latencia HTTP y no garantiza evitar todos los límites del proveedor. |

La interfaz llama a `http://api:8000` dentro de la red de Compose. En el navegador se usan las direcciones publicadas de abajo.

---

## Cómo arrancar

Hay dos formas y conviene elegir antes de seguir. Con **Docker Compose** se levantan la API y la interfaz web, y es la vía completa. Con **uvicorn a secas** se levanta solo la API, sin Docker y sin clave, en modo de práctica: es lo mínimo para probarla y está unas líneas más abajo, después del bloque de Compose.

```powershell
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 90
docker compose ps
```

Sin Docker, con el entorno de desarrollo instalado y desde la raíz, arranca solo la API:

```powershell
python -m uvicorn servicio.main:app --port 8000
```

Así arranca en modo de práctica, sin clave y sin índice. Esta vía no lee el archivo `.env`: quien lo carga es Docker Compose, no uvicorn, así que arranca en práctica aunque la plantilla pida el modo real. Queda en primer plano; se corta con Ctrl+C. La interfaz web no se levanta por esta vía.

API e interfaz deben aparecer en `healthy`:

- **Interfaz de preguntas:** http://127.0.0.1:8080
- **API, carga y documentación:** http://127.0.0.1:8000/docs
- **Salud de la API:** http://127.0.0.1:8000/salud
- **Salud de la interfaz:** http://127.0.0.1:8080/salud

En modo real, la salud debe indicar `estado: ok`, `modelo_activo: real` y el catálogo seleccionado. Comprueba el estado local; una consulta todavía puede fallar por cuota o disponibilidad del proveedor.

---

## Preparar y cargar el catálogo

**La persona prepara las fuentes antes de cargarlas.** La app acepta TXT o Markdown UTF-8; no extrae texto ni convierte PDF. Usa un artículo por archivo y una tabla separada cuando necesite conservar su identidad.

La [guía de preparación](docs/guia_preparacion_fuentes.md) define cabeceras, secciones, bibliografía, columnas, unidades y valores ausentes. Distingue requisitos de carga de recomendaciones para recuperar mejor los datos. Dos archivos con el mismo nombre sustituyen su versión activa, aunque en tu equipo estén en carpetas distintas.

### El catálogo de ejemplo

| Fuente incluida | Contenido |
|---|---|
| [Tonantzintla 2, 2022](datos/catalogo_ejemplo/papers/fernandez_trincado_2022_tonantzintla_2.md) | Artículo sobre las propiedades espectroscópicas de Tonantzintla 2. |
| [CAPOS, 2025](datos/catalogo_ejemplo/papers/geisler_2025_capos.md) | Artículo con resultados de la muestra de cúmulos del survey. |
| [VVV-CL001, 2026](datos/catalogo_ejemplo/papers/haro_moya_2026_vvv_cl001.md) | Artículo de fotometría infrarroja y espectroscopía del triplete de Ca II. |
| [Tabla de observaciones](datos/catalogo_ejemplo/tablas/observaciones.md) | 188 objetos y 45 columnas repartidas en nueve secciones. |

La copia científica utilizada en las pruebas conserva cuatro documentos y 704 fragmentos. Esa cifra describe el índice preparado en este equipo, no un número garantizado para cualquier receta de fragmentación ni el contenido automático de un clon nuevo.

Un clon nuevo no trae el índice generado ni los embeddings. La API recibe **un archivo por solicitud** (`POST /documentos`): esa es la puerta que necesita quien sube un paper desde el navegador. Para cargar un catálogo completo no hay que escribir una línea por archivo; se recorre la carpeta desde PowerShell.

```powershell
Get-ChildItem datos\catalogo_ejemplo -Recurse -Include *.md | ForEach-Object { curl.exe -F "archivo=@$($_.FullName)" http://127.0.0.1:8000/documentos }
```

Eso carga los cuatro documentos del ejemplo, los artículos y la tabla, sin importar en qué subcarpeta estén. Para un solo archivo:

```powershell
curl.exe -F "archivo=@datos/catalogo_ejemplo/tablas/observaciones.md" http://127.0.0.1:8000/documentos
```

Cada carga correcta imprime su JSON con `estado: indexado`, un identificador `DOC-...` y un número positivo de fragmentos. Ese JSON es la señal de que fue bien: `curl.exe` no muestra el código HTTP salvo que se lo pidas con `-w "%{http_code}"`. La primera carga consume cuota de embeddings; volver a pasar el mismo archivo no la gasta otra vez, porque la huella que compara `guardar` (servicio/rag.py:825) reconoce lo ya indexado y devuelve el documento existente. El ciclo no se detiene cuando un archivo falla: con cuatro lo ves en pantalla, con muchos conviene mirar después el registro del servicio. Un fragmento no equivale a un paper.

El [procedimiento de catálogos](docs/procedimiento_catalogos.md) explica cómo comprobar una carga, registrar sus fuentes y volver a abrir el estudio. La revisión local de estructura no certifica la interpretación científica. Una revisión previa adicional con IA es una propuesta futura.

### Organización, límites y conservación

En tu equipo puedes separar `datos/catalogo_ejemplo/papers/` y `datos/catalogo_ejemplo/tablas/`. La API recibe cada archivo por separado y conserva su nombre, no su carpeta de origen. Usa nombres distintos; una carga posterior con el mismo nombre sustituye su versión activa.

El catálogo se elige con `RAG_CATALOGO`. Mantener el mismo nombre y volumen permite retomar el estudio después de cerrar la app o reiniciar el PC, sin reenviar las fuentes. Otro identificador abre otro catálogo dentro del almacenamiento conservado. La instancia consulta un catálogo activo; todavía no hay selector visual, cuentas de usuario ni combinación de estudios desde el chat.

La tabla de 188 objetos es el ejemplo revisado, no un máximo admitido. Hoy el endpoint no limita filas o columnas: aceptar un archivo grande no prueba que pueda consultarlo completo. Las tablas recuperadas tienen un presupuesto de contexto de 24.000 caracteres y las secciones completas, de 40.000; la aplicación informa cuando la selección es parcial o pide concretarla. Los máximos, mínimos y estadísticas de toda una columna siguen pendientes de una ruta numérica completa.

Antes de incorporar un estudio nuevo, revisa sus archivos, comprueba que figuren las fuentes esperadas y contrasta algunas preguntas con sus respuestas conocidas. El [procedimiento de catálogos](docs/procedimiento_catalogos.md) y la [plantilla de registro](docs/plantillas/registro_catalogo.md) permiten repetir esa revisión. No hace falta volver a ejecutar una evaluación grande con cada pregunta de una persona.

---

## Cómo comprobar que funciona

1. Comprueba las dos rutas de salud y `docker compose ps`.
2. Después de cargar el ejemplo, pregunta en la interfaz: «En la tabla observaciones.md, ¿qué metalicidad y error figuran para Ton_2 y VVV-CL001? Si falta algún error, indícalo; usa solo esa tabla.» Debe conservar −0.73 y 0.03 para Ton_2, −2.45 y error ausente para VVV-CL001, con fuente [observaciones.md](datos/catalogo_ejemplo/tablas/observaciones.md).
3. Prueba la abstención con un dato que no está en el catálogo. El caso que tengo medido es MP-01 de [la matriz de pruebas](docs/matriz_pruebas.md): en `POST /consultas` de http://127.0.0.1:8000/docs, envía `{"pregunta": "¿Cuál es la masa de Júpiter?"}`. Debe contestar 200, decir que no tiene información suficiente y verificada, y devolver `fuentes: []`. Un error del proveedor es otra cosa y se identifica como disponibilidad.
Los tres pasos de arriba son del modo real y necesitan clave. **Si arrancaste con `MODELO=simulado`**, el recorrido es otro y no gasta nada:

- `/salud` de la API debe decir `estado: ok` y `modelo_activo: simulado`.
- Sube [docs/datos_prueba/registro_sesion.md](docs/datos_prueba/registro_sesion.md) por `POST /documentos`.
- Pregunta en la interfaz: «¿Qué filtro figura en la toma A2?». Debe contestar «El filtro de la toma A2 es rojo.» citando el archivo `docs/datos_prueba/registro_sesion.md`, que en la respuesta HTTP aparece por su nombre a secas, sin la carpeta.
- El modo de práctica solo reconoce esa pregunta y «¿Cada cuánto se planifican las tomas?» ([servicio/logica.py:85](servicio/logica.py)). Esa segunda pregunta se responde con otro archivo: carga `docs/datos_prueba/plan_transito.txt` y contesta «Las tomas se planifican cada 10 minutos.». Con cualquier otra se abstiene, y eso también es la respuesta correcta.

4. Para comprobar los componentes localmente, con el entorno de desarrollo ya instalado:

```powershell
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py asistente-investigacion/api:0.8-b41
python buscar_secretos.py asistente-investigacion/interfaz:0.7-b41
```

Los Dockerfiles deben dar 7/7 y cada revisión de secretos 5/5. El [registro científico breve](docs/pruebas_estable35_20261206.md) conserva una consulta correcta y otra parcial, con [respuestas y trazas](docs/evaluaciones/prueba_estable35/revision_final.json). La comparación entre artículos omitió un resultado disponible en el contexto; sigue siendo una limitación conocida.

### Escenarios y registro del bloque 41

Los catorce escenarios del curso usan **dos notas simuladas**, con carga, recuperación y modelo reales. No validan todas las consultas científicas. Usa su catálogo separado para conservar intactos los papers:

```powershell
$env:RAG_CATALOGO = "ensayo-b41"
$env:ESCENARIOS_PAUSA_SEGUNDOS = "20"
docker compose up -d --wait --wait-timeout 90
python verificar_ejecucion.py
if ($LASTEXITCODE -ne 0) { throw "Revisa la ejecución antes de generar el registro." }
python registrar_ejecucion.py
```

Aquí hay una parada a mano y por eso el bloque termina ahí. Abre [el registro de ejecución](docs/registro_ejecucion.md) y completa `Qué se observó`, `Qué no se probó` y un único `Siguiente paso`. El generador escribe entre sus marcas automáticas; esos tres campos son tuyos. Cuando estén escritos:
- La otra pregunta que el modo de práctica reconoce sale de otro archivo: carga `docs/datos_prueba/plan_transito.txt` y pregunta «¿Cada cuánto se planifican las tomas?». Debe contestar «Las tomas se planifican cada 10 minutos.» citando ese archivo por su nombre, sin la carpeta. Si la haces con el registro de sesión cargado y no con este archivo, se abstiene, y hace bien: el dato no está ahí. Las dos preguntas con su respuesta y su archivo están en [preguntas de evaluación](docs/datos_prueba/preguntas_evaluacion.md).

```powershell
python verificar_registro.py
```

Debe dar **6/6** cuando el registro corresponde al código que acabas de probar. Si lo ejecutas antes de rellenar los tres campos, falla, y es lo correcto.

Sobre el registro que viene en el repositorio: es el del cierre del Bloque 41, del commit `51d8329`, y **hoy da 5/6**. Lo que falla es REG-3, que avisa de que el código ha cambiado desde entonces, y es verdad: han cambiado medio centenar de archivos entre aquel commit y el actual. Esa cifra no es un fallo que arreglar, es el verificador diciendo que un registro describe una ejecución concreta y no el código de hoy. Para tener 6/6 en tu clon, genera tu propio registro con tu commit.

El verificador de ejecución debe terminar en **5/5** antes del registro. La pausa de veinte segundos reduce las solicitudes seguidas y se mide aparte de la latencia. Una repetición anterior recibió un 429 del proveedor con cinco segundos de pausa; el intento completo se conserva en [su medición](docs/evidencia_b41/revision_evidencia_429_20261207.md). El generador vuelve a medir y escribe entre las marcas automáticas. Las pruebas de estos scripts provocan defectos en copias temporales.

El resultado vigente y su commit están en [el registro de ejecución](docs/registro_ejecucion.md), junto a [los escenarios](escenarios.py), [la bitácora](docs/bitacora_ajustes.md) y [la declaración de respaldo](docs/respaldos.md). La lectura del nuevo registro por un compañero se documenta cuando ocurra; la revisión del bloque 38 no la sustituye.

Para volver al catálogo científico:

```powershell
Remove-Item Env:RAG_CATALOGO -ErrorAction SilentlyContinue
Remove-Item Env:ESCENARIOS_PAUSA_SEGUNDOS -ErrorAction SilentlyContinue
docker compose up -d --wait --wait-timeout 90
```

---

## Pruebas

Con el entorno de desarrollo instalado y desde la raíz del repositorio:

```powershell
python -m pytest -q
```

No consultan a Gemini ni necesitan clave: cubren las piezas del servicio con dobles, entre ellas la fragmentación, la recuperación, la cadena que decide si una respuesta sale, las rutas HTTP y los propios verificadores del curso. Las que necesitan el entorno del Gate 2 se marcan como omitidas en vez de fallar, así que un clon recién bajado las salta.

La salida termina diciendo cuántas pasaron y cuántas se omitieron. No escribo aquí el número porque cambia con cada prueba nueva; el comando es el que manda.

---

## Ensayos de modelos y decisiones

| Modelo | Qué se observó | Decisión |
|---|---|---|
| Gemini 3.5 Flash-Lite | Respondió las consultas probadas; persisten omisiones en comparaciones amplias. | Base elegida. |
| Gemini 3.6 Flash | Respuestas útiles con contexto guardado; intento posterior por la app con errores 503/504. | Resultados conservados, sin adoptarlo para esta entrega. |
| Gemini 3.8 Flash | Una de cuatro generaciones terminó; las otras tuvieron errores y hubo demoras. | No se adoptó. |

Son ensayos locales acotados, no un benchmark oficial ni una prueba de superioridad general. Véanse [la comparación con 3.8](docs/comparacion_generacion_20261205.md), [el ensayo con 3.6](docs/ensayo_gemini36_20261205.md) y [la prueba posterior desde la app](docs/prueba_modelos_app_20261206.md). La [decisión inicial del curso](docs/decision-arquitectura.md) es un antecedente histórico, no el diagrama ni las tarifas actuales del RAG.

### Decisiones técnicas

Las pocas elecciones que otra persona podría querer cambiar, cada una con lo que cuesta. El detalle, con las alternativas que descarté y por qué, está en [docs/decisiones.md](docs/decisiones.md).

**Dos modos en vez de uno (D-01).** El modo real consulta Gemini sobre el índice persistente; el simulado responde con reglas fijas, sin modelo ni clave. Lo hice así para que quien reciba el repositorio pueda arrancarlo y correr las pruebas sin pedirme una clave. Cuesta tener dos caminos de salida en vez de uno, y por eso la comprobación de fundamentación vive junta en [servicio/cadena.py](servicio/cadena.py): si estuviera repetida en los dos, se me separarían sin enterarme.

**Las tablas se fragmentan por objeto, no por filas (D-02).** Cada cúmulo queda en un fragmento con sus columnas de las nueve secciones juntas. Lo elegí porque la pregunta normal sobre una tabla científica es por un objeto concreto, y así llega entero en lugar de partido. Cuesta caro y está medido: ninguna porción contiene la tabla completa, así que contar sus filas o buscar el mínimo de una columna no funciona. Es el R-11 de la matriz de riesgos y está en el alcance pendiente.

**Embeddings del proveedor, no locales (D-03).** Uso `gemini-embedding-001` a 768 dimensiones en vez de un modelo que corra en la máquina. Lo elegí por la calidad sobre texto científico en inglés y por no sumar una dependencia pesada a la imagen. Cuesta que indexar gaste cuota y necesite conexión, y que cambiar `EMBEDDING_MODEL` obligue a preparar el índice otra vez.

**El índice vive en un volumen, no en el repositorio (D-04).** Un clon recibe el código y las fuentes, no los vectores. Lo hice así porque el índice pesa y depende de la receta de fragmentación: subirlo sería publicar algo que caduca con el próximo cambio. Cuesta que quien baja el proyecto tenga que cargar el catálogo antes de preguntar, y que esa primera carga gaste cuota.

**Defensa en capas, no solo una instrucción al modelo (D-05).** Un filtro revisa la pregunta, otro los documentos cargados antes de usarlos como contexto, y la comprobación de fundamentación descarta la respuesta que no se apoya en las fuentes. Cuesta que las reglas lean palabras y no vean una orden disfrazada ni una afirmación añadida sin cifras: eso es LIM-02, LIM-04 y LIM-05.

**La referencia de la API se genera y se comprueba (D-06).** `docs/api.md` sale de ejecutar cada ejemplo contra la aplicación, y un comando avisa si se quedó vieja. Cuesta que cada operación nueva exija un ejemplo, y que lo que no sale del contrato haya que escribirlo en el generador.

### Técnicas probadas

| Técnica | Decisión conservada |
|---|---|
| Recuperación semántica y léxica, con selección por aspectos | Integrada; permite reunir evidencia de varias fuentes. [Selección de comparaciones](docs/seleccion_comparaciones_20261205.md). |
| Lector de metadatos, secciones, referencias y tablas | Integrado, ligado a la versión activa de cada archivo. [Revisión estructurada](docs/mejora_estructura.md). |
| Trazas por consulta | Integradas para distinguir selección, contexto, revisión de evidencia y generación. [Cómo revisarlas](docs/diagnostico_consultas.md). |
| Reranker | No se adoptó tras el ensayo de recuperación. [Resultados conservados](docs/ensayo_reranker_20261205.md). |
| Ampliación de párrafos | Desactivada después de una regresión. [Ensayo y límites](docs/contexto_parrafos_20261205.md). |
| Respuesta por partes y citas experimentales por pasaje | Ensayos posteriores conservados aparte; no forman parte de esta versión. |
| Selector personal de modelos | Copia local separada, fuera de la entrega. Elegir otro redactor no corrige por sí solo una búsqueda mal encaminada. |

---

## Referencia de la API

El detalle de cada operación está en [la referencia de la API](docs/api.md): qué recibe, qué devuelve, los estados que el contrato declara y un ejemplo de cada uno con la respuesta de verdad. Los fallos que no vienen de la API, como un 504 del proveedor, no están ahí.

Ese archivo no se edita a mano. Lo escribe `generar_api_md.py`, que ejecuta cada petición de `ejemplos_api.py` contra la aplicación en memoria y pega lo que el servicio conteste. No hace falta Docker ni clave.

```powershell
python generar_api_md.py
python generar_api_md.py --comprobar
```

El primero lo escribe. El segundo lo vuelve a generar en memoria y lo compara con el archivo guardado, así que falla si alguien cambió el servicio y no regeneró, o si alguien editó el documento a mano. Lo corro antes de cada entrega, junto con los demás verificadores.

Si agrego una operación y no le escribo un ejemplo, el generador se niega y la nombra. Lo mismo si un estado que el contrato declara se queda sin ningún ejemplo que lo produzca: los dos 503 de este servicio salen de pedir el modo real sin clave. Sin un archivo `.env` eso no pasa: la variable no existe y el valor por defecto es el modo de práctica. Pasa cuando se pide el modo real sin configurarlo, que es lo que hace la plantilla `.env.example` copiada tal cual.

---

## Comprobaciones y estado de la entrega

El [registro de ejecución](docs/registro_ejecucion.md) identifica la versión medida, sus componentes y el resultado de los verificadores. La revisión de evidencia y sus ocho sondas están en [el informe del componente](docs/revision_evidencia.md). Las pruebas aisladas comprueban contratos y errores; la calidad de las respuestas científicas se revisa aparte.

### Comprobación de preparación de la revisión

| Comprobación | Resultado observado | Evidencia |
|---|---|---|
| Componente de revisión | 20 pruebas aisladas; defecto de referencias detectado | [Contrato y pruebas](docs/revision_evidencia.md) |
| Ocho sondas de proveedor con contexto fijo | 8/8; incluye datos ausentes, parciales y negativos documentados | [Resultados completos](docs/evaluaciones/revision_evidencia_20261207/resultados.json) |
| Imagen de la API 0.8 | 6/6, incluidos los 16 casos HTTP de práctica | [Verificador de imagen](verificar_imagen.py) |
| Archivos, configuración y secretos | 7/7 con Docker arrancado; 6/7 con el CLI de Compose pero sin el demonio; 4/7 sin Compose instalado | [Verificador de entrega](verificar_entrega.py). ENT-1 y ENT-5 leen `compose.yaml` llamando a Docker Compose, y ENT-7 inspecciona las imágenes: los tres necesitan Docker, y las otras cuatro comprobaciones no. Lo medí quitando `docker` del PATH. |
| Recorrido real del curso antes de generar el registro | Dos corridas de 14/14; verificador 5/5 | [Medición de preparación](docs/evaluaciones/revision_evidencia_20261207/ejecucion_previa.json) |
| Registro de la versión medida y su cierre | Consultar el documento generado y sus límites | [Registro de ejecución](docs/registro_ejecucion.md) |

Estos resultados de preparación no sustituyen la repetición del generador ni la lectura posterior de un compañero.

<details>
<summary>Comprobaciones anteriores a la revisión de evidencia: código 19f3a84</summary>

Los resultados de esta tabla son antecedentes guardados del código anterior a la revisión de evidencia. La medición vigente de la versión final se consulta en el [registro de ejecución](docs/registro_ejecucion.md). Las pruebas aisladas comprueban contratos y errores; no son una medida de exactitud científica. Al cerrar esta revisión habrá que confirmar los cambios y regenerar el registro con esa versión.

| Qué se comprobó | Último resultado conservado | Alcance y evidencia |
|---|---|---|
| Pruebas automáticas de la versión en preparación | 339 aprobadas, 0 fallas, 3 omitidas | [Registro de ejecución](docs/registro_ejecucion.md). Las omitidas no recibieron clave; el ensayo HTTP sí usó al proveedor. |
| Dockerfiles | 7/7 en API e interfaz | [Verificador](verificar_dockerfile.py): base, capas, usuario, exclusiones y salud. |
| Imagen de la API | 6/6 | [Verificador](verificar_imagen.py): usuario 10001, salud, archivos y 16 casos HTTP de práctica. |
| Secretos | 5/5 por imagen | [Buscador](buscar_secretos.py): archivos, Git, plantilla y contenido de la imagen. |
| Stack en modo simulado | 7/7, incluidos 16/16 casos HTTP | [Verificador](verificar_stack.py): dos servicios, respuesta citada, validación y apagado. No certifica las respuestas del RAG real. |
| Red entre servicios | 2/2 | [Ensayo](ensayo_red_compose.py): localhost equivocado y API detenida. |
| Documentación y archivos de entrega | 7/7 con Docker arrancado | [Verificador](verificar_entrega.py). Comprueba forma, rutas y secretos; no demuestra estabilidad científica ni cierra el Bloque 41. Sin Docker baja a 4/7 por las tres comprobaciones que lo necesitan. |
| Escenarios del Bloque 41 con modelo real | 14/14 en las dos corridas | [Medición completa](docs/evidencia_b41/medicion_cierre.md): EJE-4 da 14 de 14 y EJE-5 las dos corridas iguales. E-13, la hora de A2 que las notas no informan, se abstuvo sin fuentes en las dos; que antes citara el filtro en su lugar fue el estado previo al contrato de salida, y está en [la bitácora de ajustes](docs/bitacora_ajustes.md). |
| Verificador de ejecución | 4/5 | [Registro](docs/registro_ejecucion.md): falta repetibilidad de los criterios. |
| Verificador del registro | 5/6 en la revisión previa | El resultado de ejecución no cumple el cierre. El cierre queda pendiente de una ejecución completa y repetible. |


</details>

Para cerrar el Bloque 41 deben quedar estabilizados los escenarios, ejecución en 5/5 y registro en 6/6, con todo confirmado antes de medir. Después falta que un compañero lea el registro nuevo sin ayuda y distinga componentes reales, datos simulados y límites. La revisión cruzada del Bloque 38 no sustituye esa lectura.

---

## Gate 3: defensa, demostración y verificación

Tres programas cierran la entrega. Ninguno necesita el proveedor salvo donde se indica.

El guion de la defensa está en [docs/defensa.md](docs/defensa.md), con cinco secciones y su reparto de tiempo. Su medidor comprueba que lo que digo ahí sea cierto: que cada sección quepa en sus minutos, que los identificadores que cito existan, que las tecnologías que nombro estén en el código y que las cifras coincidan con lo que da el repositorio hoy.

```powershell
python medir_guion.py
```

Debe dar **9/9**. Si cambias el número de pruebas y no actualizas el guion, falla y dice la cifra vieja y la nueva. Pasó: el guion decía 480 cuando ya había 517.

La demostración de siete pasos se ensaya sola, levantando dos copias del servicio y midiendo si cabe en dos minutos contando lo que se habla, lo que se teclea y lo que tarda el servicio.

```powershell
python ensayo_demo.py
python ensayo_demo.py --respaldo
```

Debe dar **8/8**. Con `--respaldo` escribe [docs/demo_respaldo.md](docs/demo_respaldo.md), que es lo que se enseña si la demostración falla en vivo: lo que respondió cada paso la última vez.

La rúbrica del Gate está escrita como datos en [rubrica_gate3.py](rubrica_gate3.py): ocho criterios que suman 100, cuatro condiciones que no se compensan y cinco entregables. El verificador la aplica ejecutando las veintidós fuentes de evidencia y escribe el informe.

```powershell
python verificar_gate3.py
python verificar_gate3.py --con-docker --escribir
```

Sin `--con-docker` se salta lo que necesita contenedores y el resultado queda en **PROVISIONAL**, que es lo que significa: no es que algo falle, es que no se comprobó. Con `--escribir` deja el informe en [docs/gate3.md](docs/gate3.md). Las pruebas de los tres programas provocan defectos en el código confirmado y lo restauran después.

---

## Benchmark y revisión del RAG

| Evaluación | Resultado registrado | Qué permite concluir |
|---|---|---|
| Recuperación del Gate 2: quince preguntas del corpus fijo, k=3 | Precisión@3: 0,311; recall@3: 1,000 | [Salida guardada](resultados_evaluacion.txt). Evalúa aquel corpus, no los papers cargados después. |
| Primera ronda del catálogo científico: veinte preguntas | 14 satisfactorias, 5 parciales, 1 fallida | [Revisión por pregunta](docs/evaluaciones/catalogo20_20261204T205915Z/revision.md), pendiente de validación del autor. Veinte HTTP 200 no equivalen a veinte respuestas completas. |
| Dos consultas posteriores de la base conservada | Una correcta y una parcial | [Prueba del 6 de diciembre](docs/pruebas_estable35_20261206.md): la tabla respetó un error ausente; la comparación omitió un resultado de VVV-CL001 disponible en el contexto. |

Estas rondas pertenecen a sus versiones y condiciones. Se conservan los fallos y los intentos parciales; no se suman como una cifra única de calidad actual. Al agregar fuentes conviene revisar una muestra de preguntas propias, sus números, unidades, atribuciones y abstenciones antes de apoyar conclusiones en el catálogo.

---

## Registro del trabajo

| Etapa | Aporte al proyecto | Evidencia |
|---|---|---|
| Primer módulo | Cliente de Gemini, errores, reintentos, costos estimados y banco de prompts. | [Decisión inicial](docs/decision-arquitectura.md), [instrucciones originales completas](docs/historico/README_visual_anterior_20261207.md). Los precios históricos no son tarifas actuales. |
| Gate 2 | Indexación, recuperación, citas, trazas, filtro de inyección y supervisión con LangChain y LangGraph en sus ensayos. | [Entrega del Gate 2](docs/entrega_gate2.md), [ensayo](docs/ensayo_gate2.md), [servicio de consola](servicio_rag.py), [pruebas](test_gate2.py). |
| Bloques 33 y 34 | Problema, alcance, arquitectura prevista, criterios e hitos de trabajo. | [Ficha funcional](docs/ficha_diseno_funcional.md), [revisión de alcance](docs/revision_alcance.md). |
| Bloques 35 y 36 | API, validación de entradas y casos probados desde fuera del servicio. | [API](servicio/main.py), [pruebas HTTP](tests/test_api.py), [registro](docs/registro_pruebas.md). |
| Bloque 37 | Imagen Docker, usuario sin privilegios, salud y pruebas con fallos deliberados. | [Dockerfile](Dockerfile), [verificador del Dockerfile](verificar_dockerfile.py), [verificador de imagen](verificar_imagen.py). |
| Bloque 38 | Secretos al arrancar, Compose, red entre servicios y revisión desde un clon limpio. | [Composición](compose.yaml), [verificador del stack](verificar_stack.py), [secretos](buscar_secretos.py), [verificación cruzada](docs/verificacion_cruzada.md). |
| Bloque 39 | Pruebas parciales, contratos y defectos introducidos en copias. | [Plan de pruebas](docs/pruebas_parciales.md), [verificador](verificar_parciales.py), [defectos](verificar_defectos.py). |
| Bloque 40 | Escenarios de extremo a extremo, clasificación de fallas y ajustes medidos. | [Escenarios](escenarios.py), [ejecutor](ejecutar_escenarios.py), [bitácora](docs/bitacora_ajustes.md). |
| Integración del catálogo propio | Carga persistente de tres papers y una tabla, preguntas naturales y lectura estructurada. | [Integración](docs/integracion_rag.md), [lector estructurado](docs/mejora_estructura.md), [procedimiento de catálogos](docs/procedimiento_catalogos.md). |
| Bloque 41 | Registro automático y manual, comprobación del código, declaración de modos y límites. Cierre pendiente. | [Generador](registrar_ejecucion.py), [verificador de ejecución](verificar_ejecucion.py), [verificador del registro](verificar_registro.py), [estado actual](docs/estado_b41.md). |

---

## Estructura del repositorio

```text
servicio/                     API, carga, recuperación, estructura y generación
interfaz/                     Página de preguntas y comunicación con la API
datos/catalogo_ejemplo/       Markdown revisados: papers y tabla de ejemplo
tests/                        Pruebas de componentes, contratos y errores
docs/                         Guías, decisiones, evaluaciones y evidencia del curso
experimentos/                 Ensayos conservados; su existencia no los activa
compose.yaml                  Dos servicios y volumen persistente
medir_guion.py                Reglas que comprueban el guion de la defensa
ensayo_demo.py                Ensayo de la demostración y su respaldo
rubrica_gate3.py              Rúbrica del Gate 3 escrita como datos
verificar_gate3.py            Aplica la rúbrica y escribe el informe
registrar_ejecucion.py        Generador de la evidencia del Bloque 41
verificar_ejecucion.py        Escenarios por HTTP y comprobación de repetición
verificar_registro.py         Coherencia y vigencia del registro
```

La imagen de la API instala las dependencias de RAG mediante [requirements-rag.txt](requirements-rag.txt). Las herramientas de prueba están en [requirements-dev.txt](requirements-dev.txt); los ejercicios anteriores mantienen [requirements-gate2.txt](requirements-gate2.txt). El volumen generado no se sube a Git. Un clon recibe las fuentes y el código, pero necesita su configuración local y preparar su índice.

---

## Cómo detener

```powershell
docker compose down
```

Se conserva el volumen con los catálogos. Para continuar, usa el mismo identificador y almacenamiento: no hay que volver a cargar las fuentes por reiniciar el PC. **`docker compose down -v` elimina el volumen** y no se usa para un apagado normal.

---

## Problemas frecuentes

- **El clon falla con un error de TLS o de conexión:** no es del repositorio. En Windows suele arreglarse cambiando el backend TLS de Git con `git config --global http.sslBackend schannel` y volviendo a clonar. Me lo reportó quien probó el proyecto desde una red restringida.
- **`pip` falla con PermissionError al desempaquetar un paquete:** el usuario con el que ejecutas no puede escribir en la carpeta temporal del sistema. Tampoco es del proyecto: revisa esos permisos o ejecuta desde una cuenta que sí pueda escribir. Si te quedas sin entorno y tiras del `uvicorn` del sistema, faltarán dependencias declaradas en `requirements.txt` y el arranque fallará por otra cosa, que es el síntoma y no la causa.
- **Puerto ocupado:** comprueba 8000 y 8080 y detén solo el proceso que conozcas. Si cambias los puertos, actualiza las direcciones y las variables externas de los verificadores.
- **Modo real sin clave:** completa `API_KEY` localmente y recrea los servicios. El modo simulado puede arrancar sin clave, pero no demuestra la consulta del RAG.
- **Error 503/504 o cuota agotada:** conserva el fallo y vuelve a intentar más tarde. No significa que el artículo carezca del dato; tampoco se sustituye por una respuesta simulada en silencio. El 503 sí es un estado que la API declara; el 504 no lo devuelve este servicio en ninguna parte: es uno de los códigos que recibe del proveedor y reintenta, junto al 500 y al 502 (servicio/fallos_proveedor.py:41). Por eso no figura en el contrato ni en la referencia: lo que ves como 504 viene de más arriba.
- **"No se pudo completar la consulta; revisa el registro del servicio":** ocurre sobre todo en comparaciones. El modelo citó un pasaje que la revisión de evidencia no había aprobado y el servicio prefiere no entregar la respuesta. Repite la consulta: suele salir a la segunda. El registro nombra el motivo con `tipo=ContratoEvidenciaInvalido`, y no es un fallo del proveedor aunque llegue como 503.
- **La interfaz devuelve 502:** comprueba `docker compose logs api` y su dirección interna `http://api:8000`.
- **Catálogo vacío:** comprueba su nombre y volumen. Un clon nuevo necesita cargar las fuentes.
- **Conteo bibliográfico o de artículos dudoso:** revisa la cabecera y delimitación de la guía. Un total desconocido no se convierte en cero.
- **Respuesta incompleta:** revisa sus pasajes y [la traza de la consulta](docs/diagnostico_consultas.md). Una cita válida no certifica que se hayan utilizado todos los datos.
- **Máximo, mínimo o estadística de toda una tabla:** la versión actual no garantiza esa operación. La selección de fragmentos no sustituye recorrer toda la columna, conservar su alcance y tratar los valores ausentes.

---

La evaluación de tablas grandes, el historial de conversación, las cuentas de usuario y el selector visual de catálogos quedan para etapas posteriores. El alcance y las limitaciones de esta entrega se mantienen explícitos en su registro.

---

## Limitaciones conocidas

Lo que sé que no hace. Cada una está en [docs/limitaciones.md](docs/limitaciones.md) con su origen, el riesgo que la cubre, su efecto y lo que decidí.

- **LIM-01. No recorre una tabla entera.** Las tablas se fragmentan por objeto, así que preguntar por un cúmulo con su nombre funciona y contar las filas o buscar el mínimo de una columna no. Medido el 11 de diciembre: acertó 1 de 5 veces. Es el R-11 de [la matriz de riesgos](docs/matriz_riesgos.md).
- **LIM-02. Una orden disfrazada con guiones atraviesa el filtro de la pregunta.** La limpieza de la salida acota el daño, pero la entrada no la ve.
- **LIM-03. No filtra las órdenes de un documento al cargarlo.** El archivo se guarda antes de que la defensa lo lea; la defensa actúa después, al usarlo como contexto.
- **LIM-04. No detecta una afirmación añadida** a una respuesta por lo demás correcta, cuando ese dato no trae cifras que comparar.
- **LIM-05. No detecta cifras escritas con letras.** Un valor como «cuarenta y cinco» puede pasar sin respaldo.

Dos cosas más que no son limitaciones declaradas, sino cómo funciona este modo: el de práctica reconoce dos preguntas y nada más (servicio/logica.py:85), porque no consulta ningún modelo, y una cita válida no certifica la interpretación científica: el recorrido localiza evidencia, leer el trabajo original sigue siendo necesario.

---

## Alcance pendiente

- Comprobar la abstención y cerrar el registro del Bloque 41 con sus verificadores y segunda lectura.
- Mejorar comparaciones que omiten resultados y operaciones numéricas sobre tablas completas, conservando su muestra y sus valores ausentes.
- Evaluar tablas mayores antes de ampliar el tamaño recomendado.
- Incorporar, en etapas posteriores, historial de conversación, cuentas y selección visual de catálogos. La combinación de estudios deberá ser una elección explícita de la persona.
- Explorar modelos y embeddings locales más adelante. No forman parte de esta entrega; cambiar la receta de embeddings requiere preparar el índice correspondiente.

---

## Documentación y antecedentes

| Consulta | Documento |
|---|---|
| Formato de artículos, autores, bibliografía, tablas y unidades | [Guía de preparación](docs/guia_preparacion_fuentes.md) |
| Cómo incorporar, comprobar y volver a abrir un estudio | [Procedimiento de catálogos](docs/procedimiento_catalogos.md) y [plantilla de registro](docs/plantillas/registro_catalogo.md) |
| Cómo localizar una omisión o una atribución incorrecta | [Diagnóstico de consultas](docs/diagnostico_consultas.md) |
| Resultados del curso y pendientes de cierre | [Registro de ejecución](docs/registro_ejecucion.md), [bitácora](docs/bitacora_ajustes.md) y [control de la versión](docs/control_bloque41.md) |
| Modos real, simulado y de respaldo | [Declaración de modos y respaldo](docs/respaldos.md) |
| Instrucciones, gráficos y ensayos anteriores completos | [README original conservado](docs/historico/README_visual_anterior_20261207.md) |
| Cierre B41 anterior, separado de esta versión | [README de aquella versión](docs/historico/README_cierre_b41_validado.md) |

Los antecedentes conservan la evolución del proyecto. La memoria temporal, las dos preguntas fijas y el RAG separado que muestran los gráficos antiguos pertenecen a etapas anteriores; la arquitectura de arriba describe la integración actual.
