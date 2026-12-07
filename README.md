# Asistente de investigación

Este prototipo permite consultar un conjunto propio de artículos y tablas, comparar resultados y volver al archivo que respalda una respuesta. Recibe fuentes preparadas en TXT o Markdown y conserva un catálogo persistente para seguir consultándolo después de cerrar la aplicación.

Está pensado para investigadores y estudiantes que trabajan con bibliografía acotada. El catálogo de ejemplo contiene tres artículos sobre cúmulos globulares y una tabla. Las respuestas incluyen fuentes y extractos para revisarlas: todavía pueden omitir datos o interpretar mal una conclusión, por lo que no sustituyen la lectura del trabajo original.

---

## Arquitectura de la aplicación

| Pieza | Qué hace |
|---|---|
| Interfaz web | Recibe la pregunta y muestra la respuesta, sus fuentes y la evidencia. |
| API con FastAPI | Recibe documentos, valida consultas y coordina el recorrido. |
| Lector de documentos | Reconoce metadatos, secciones, bibliografía y tablas cuando su formato lo permite. |
| Chroma | Conserva fragmentos y sus representaciones numéricas para buscar en el catálogo elegido. |
| Gemini | Prepara la búsqueda y redacta la respuesta a partir de los pasajes recuperados. |

**Carga:** archivo revisado → estructura y fragmentos → embeddings → catálogo persistente.

**Consulta:** pregunta natural → plan de búsqueda → recuperación semántica y por palabras → respuesta con fuentes y extractos.

Esta entrega usa `gemini-3.5-flash-lite`. Conserva la selección de evidencia por aspectos y las aclaraciones de la respuesta. La ampliación experimental de párrafos está desactivada. Los ensayos posteriores de respuesta por partes y citas por pasaje, y el selector experimental de modelos, quedan fuera de esta entrega.

---

## Requisitos

- Docker con Compose: comprueba `docker compose version`.
- Puertos **8000** y **8080** libres. En PowerShell: `Get-NetTCPConnection -LocalPort 8000,8080 -State Listen -ErrorAction SilentlyContinue`.
- Una clave de Gemini con conexión y cuota para generación y embeddings. El modo real requiere esa clave.
- Para los verificadores locales: Python 3.11 o superior y `requirements-dev.txt`.

Los comandos parten de la raíz del repositorio. Los ejemplos usan PowerShell; en Bash puedes copiar el ejemplo con `cp .env.example .env` y activar el entorno con `source .venv/bin/activate`.

## Configuración

Si todavía no tienes `.env`, crea tu copia local:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Completa la clave en tu equipo y conserva un `.env` existente. Obtén tu clave personal en [Google AI Studio](https://aistudio.google.com/apikey). No se incluye en Git ni en la imagen.

| Variable | Qué significa |
|---|---|
| `API_KEY` | Secreto del proveedor. Obligatorio en modo real; no lo escribas en respuestas, capturas o documentación. |
| `MODEL_NAME` | Modelo de preparación de búsquedas y selección de tablas: `gemini-3.5-flash-lite`. |
| `MODEL_RESPUESTA` | Modelo que redacta: `gemini-3.5-flash-lite` en esta entrega. |
| `MODELO` | `real` conecta el catálogo a Gemini; `simulado` conserva las reglas de práctica del curso. |
| `PERMITIR_RESPALDO` | `0` en esta entrega. `1` permite el sustituto de práctica si el cliente solicitado no puede iniciarse. No oculta errores posteriores del proveedor. |
| `ENTORNO` | Configuración de entorno: `desarrollo` por omisión. |
| `RAG_CATALOGO` | Catálogo activo; inicialmente `cumulos-prototipo`. El mismo nombre y volumen permiten volver a abrirlo. |
| `RAG_COMPARACION_ASPECTOS` | `1` conserva la selección de pasajes por aspectos para comparaciones. |
| `RAG_CONTEXTO_PARRAFOS` | Mantener `0`: el ensayo con párrafos ampliados no se adoptó. |

La interfaz llama a `http://api:8000` dentro de la red de Compose. En el navegador se usan las direcciones publicadas de abajo.

## Cómo arrancar

```powershell
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 90
docker compose ps
```

API e interfaz deben aparecer en `healthy`:

- **Interfaz de preguntas:** http://127.0.0.1:8080
- **API, carga y documentación:** http://127.0.0.1:8000/docs
- **Salud de la API:** http://127.0.0.1:8000/salud
- **Salud de la interfaz:** http://127.0.0.1:8080/salud

En modo real, la salud debe indicar `estado: ok`, `modelo_activo: real` y el catálogo seleccionado. Comprueba el estado local; una consulta todavía puede fallar por cuota o disponibilidad del proveedor.

## Preparar y cargar el catálogo

**La persona prepara las fuentes antes de cargarlas.** La app acepta TXT o Markdown UTF-8; no extrae texto ni convierte PDF. Usa un artículo por archivo y una tabla separada cuando necesite conservar su identidad.

La [guía de preparación](docs/guia_preparacion_fuentes.md) define cabeceras, secciones, bibliografía, columnas, unidades y valores ausentes. Distingue requisitos de carga de recomendaciones para recuperar mejor los datos. Dos archivos con el mismo nombre sustituyen su versión activa, aunque en tu equipo estén en carpetas distintas.

Un clon nuevo no trae el índice generado ni los embeddings. Puedes cargar tus fuentes por `POST /documentos` en la documentación de la API, un archivo por solicitud. Para usar el ejemplo incluido:

```powershell
curl.exe -F "archivo=@datos/catalogo_ejemplo/papers/fernandez_trincado_2022_tonantzintla_2.md" http://127.0.0.1:8000/documentos
curl.exe -F "archivo=@datos/catalogo_ejemplo/papers/geisler_2025_capos.md" http://127.0.0.1:8000/documentos
curl.exe -F "archivo=@datos/catalogo_ejemplo/papers/haro_moya_2026_vvv_cl001.md" http://127.0.0.1:8000/documentos
curl.exe -F "archivo=@datos/catalogo_ejemplo/tablas/observaciones.md" http://127.0.0.1:8000/documentos
```

Cada carga correcta devuelve HTTP 201, `estado: indexado`, su identificador y un número positivo de fragmentos. La primera carga consume cuota de embeddings. Un fragmento no equivale a un paper.

El [procedimiento de catálogos](docs/procedimiento_catalogos.md) explica cómo comprobar una carga, registrar sus fuentes y volver a abrir el estudio. La revisión local de estructura no certifica la interpretación científica. Una revisión previa adicional con IA es una propuesta futura.

## Cómo comprobar que funciona

1. Comprueba las dos rutas de salud y `docker compose ps`.
2. Después de cargar el ejemplo, pregunta en la interfaz: «En la tabla observaciones.md, ¿qué metalicidad y error figuran para Ton_2 y VVV-CL001? Si falta algún error, indícalo; usa solo esa tabla.» Debe conservar −0.73 y 0.03 para Ton_2, −2.45 y error ausente para VVV-CL001, con fuente [observaciones.md](datos/catalogo_ejemplo/tablas/observaciones.md).
3. Prueba una pregunta sobre un dato ausente. Una abstención conserva `fuentes: []`; un error del proveedor se identifica como disponibilidad.
4. Para comprobar los componentes localmente:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m pytest -q
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py asistente-investigacion/api:0.7-b41
python buscar_secretos.py asistente-investigacion/interfaz:0.7-b41
```

Los Dockerfiles deben dar 7/7 y cada revisión de secretos 5/5. El [registro científico breve](docs/pruebas_estable35_20261206.md) conserva una consulta correcta y otra parcial, con [respuestas y trazas](docs/evaluaciones/prueba_estable35/revision_final.json). La comparación entre artículos omitió un resultado disponible en el contexto; sigue siendo una limitación conocida.

### Escenarios y registro del bloque 41

Los catorce escenarios del curso usan **dos notas simuladas**, con carga, recuperación y modelo reales. No validan todas las consultas científicas. Usa su catálogo separado para conservar intactos los papers:

```powershell
$env:RAG_CATALOGO = "ensayo-b41"
$env:ESCENARIOS_PAUSA_SEGUNDOS = "5"
docker compose up -d --wait --wait-timeout 90
python verificar_ejecucion.py
if ($LASTEXITCODE -ne 0) { throw "Revisa la ejecución antes de generar el registro." }
python registrar_ejecucion.py
python verificar_registro.py
```

El verificador de ejecución debe terminar en **5/5** antes del registro. La pausa de cinco segundos reduce las solicitudes seguidas y se mide aparte de la latencia. El generador vuelve a medir y escribe entre las marcas automáticas. Completa debajo `Qué se observó`, `Qué no se probó` y un único `Siguiente paso`; luego el verificador del registro debe dar **6/6**. Las pruebas de estos scripts provocan defectos en copias temporales.

El resultado vigente y su commit están en [el registro de ejecución](docs/registro_ejecucion.md), junto a [los escenarios](escenarios.py), [la bitácora](docs/bitacora_ajustes.md) y [la declaración de respaldo](docs/respaldos.md). La lectura del nuevo registro por un compañero se documenta cuando ocurra; la revisión del bloque 38 no la sustituye.

Para volver al catálogo científico:

```powershell
Remove-Item Env:RAG_CATALOGO -ErrorAction SilentlyContinue
Remove-Item Env:ESCENARIOS_PAUSA_SEGUNDOS -ErrorAction SilentlyContinue
docker compose up -d --wait --wait-timeout 90
```

## Ensayos de modelos y decisiones

| Modelo | Qué se observó | Decisión |
|---|---|---|
| Gemini 3.5 Flash-Lite | Respondió las consultas probadas; persisten omisiones en comparaciones amplias. | Base elegida. |
| Gemini 3.6 Flash | Respuestas útiles con contexto guardado; intento posterior por la app con errores 503/504. | Resultados conservados, sin adoptarlo para esta entrega. |
| Gemini 3.8 Flash | Una de cuatro generaciones terminó; las otras tuvieron errores y hubo demoras. | No se adoptó. |

Son ensayos locales acotados, no un benchmark oficial ni una prueba de superioridad general. Véanse [la comparación con 3.8](docs/comparacion_generacion_20261205.md), [el ensayo con 3.6](docs/ensayo_gemini36_20261205.md) y [la prueba posterior desde la app](docs/prueba_modelos_app_20261206.md). La [decisión inicial del curso](docs/decision-arquitectura.md) es un antecedente histórico, no el diagrama ni las tarifas actuales del RAG.

## Cómo detener

```powershell
docker compose down
```

Se conserva el volumen con los catálogos. Para continuar, usa el mismo identificador y almacenamiento: no hay que volver a cargar las fuentes por reiniciar el PC. **`docker compose down -v` elimina el volumen** y no se usa para un apagado normal.

## Problemas frecuentes

- **Puerto ocupado:** comprueba 8000 y 8080 y detén solo el proceso que conozcas. Si cambias los puertos, actualiza las direcciones y las variables externas de los verificadores.
- **Modo real sin clave:** completa `API_KEY` localmente y recrea los servicios. El modo simulado puede arrancar sin clave, pero no demuestra la consulta del RAG.
- **Error 503/504 o cuota agotada:** conserva el fallo y vuelve a intentar más tarde. No significa que el artículo carezca del dato; tampoco se sustituye por una respuesta simulada en silencio.
- **La interfaz devuelve 502:** comprueba `docker compose logs api` y su dirección interna `http://api:8000`.
- **Catálogo vacío:** comprueba su nombre y volumen. Un clon nuevo necesita cargar las fuentes.
- **Conteo bibliográfico o de artículos dudoso:** revisa la cabecera y delimitación de la guía. Un total desconocido no se convierte en cero.
- **Respuesta incompleta:** revisa sus pasajes y [la traza de la consulta](docs/diagnostico_consultas.md). Una cita válida no certifica que se hayan utilizado todos los datos.
- **Máximo, mínimo o estadística de toda una tabla:** la versión actual no garantiza esa operación. La selección de fragmentos no sustituye recorrer toda la columna, conservar su alcance y tratar los valores ausentes.

---

La evaluación de tablas grandes, el historial de conversación, las cuentas de usuario y el selector visual de catálogos quedan para etapas posteriores. El alcance y las limitaciones de esta entrega se mantienen explícitos en su registro.
