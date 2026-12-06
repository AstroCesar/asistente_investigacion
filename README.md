# Asistente de investigación

Este prototipo consulta un catálogo de artículos y tablas preparados en TXT o Markdown. Combina pasajes recuperados con datos estructurados del documento: secciones, bibliografía y tablas. Las respuestas conservan su fuente para poder revisarlas.

Esta copia local añade el lector estructurado. El cierre B41 anterior se conserva sin cambios en `_cierre_b41_20261204_63e6070f`. Su [README](docs/historico/README_cierre_b41_validado.md) y su registro describen aquella versión; sus cifras no se atribuyen automáticamente a esta iteración.

## Qué cambia

Al cargar un archivo se identifica su estructura una vez y se conserva junto al índice, ligada a la versión activa. El planificador interpreta la pregunta y puede consultar metadatos, contar o listar entradas, leer secciones completas o reunir varias fuentes. Los conteos reconocidos se calculan localmente; el modelo no necesita contar fragmentos ni recibir toda la bibliografía para conocer su tamaño.

Los cambios y sus comprobaciones están en [la revisión de esta mejora](docs/mejora_estructura.md). Los tres artículos y la tabla se conservan en `datos/catalogo_ejemplo/`.

## Requisitos

- Docker con Compose disponible: `docker compose version`.
- Puertos 8092 y 8093 libres para esta copia. Las versiones anteriores usan otros puertos.
- Una clave local de Gemini, conexión y cuota para generación y embeddings nuevos.
- Para pruebas locales: Python y las dependencias de `requirements-dev.txt`.

## Configuración

Si no tienes configuración, copia `.env.example` como `.env` con `Copy-Item .env.example .env`. Conserva un archivo existente. La clave no se añade a Git ni a la imagen.

| Variable | Uso |
|---|---|
| `API_KEY` | Secreto del proveedor, configurado solo en tu equipo. |
| `MODEL_NAME` | Modelo que prepara la búsqueda y selecciona tablas; inicialmente `gemini-3.5-flash-lite`. También redacta cuando `MODEL_RESPUESTA` está vacío. |
| `MODEL_RESPUESTA` | Opcional: cambia solo el modelo que redacta. Vacío conserva el comportamiento anterior. |
| `MODELO` | Usa `real` para consultar este catálogo. `simulado` conserva las reglas de práctica anteriores. |
| `PERMITIR_RESPALDO` | Mantener desactivado para esta prueba; el respaldo simulado no sustituye una consulta al catálogo. |
| `ENTORNO` | Configuración de entorno, por defecto `desarrollo`. |
| `RAG_CATALOGO` | Catálogo activo; esta copia utiliza `cumulos-prototipo` en su propio volumen. |
| `RAG_COMPARACION_ASPECTOS` | `1` activa el ensayo de selección por aspectos; `0` conserva la selección anterior. No modifica los documentos ni los vectores. |
| `RAG_CONTEXTO_PARRAFOS` | `1` prueba párrafos completos de la misma fuente y versión; por defecto `0`. La prueba con proveedor real sigue pendiente; no cambia los embeddings de documentos. |
| `TRAZAS_HABILITADAS` | Esta composición usa `1` para guardar el diagnóstico local de cada consulta. |
| `TRAZAS_DIRECTORIO` | `/datos_rag/trazas`, dentro del volumen; conserva los registros al apagar normalmente. |

La interfaz llama internamente a `API_URL: http://api:8000`. Los puertos publicados son 8092 y 8093.

## Cómo arrancar

```powershell
docker compose config --quiet
docker compose up -d --build --wait
```

- Interfaz de preguntas: http://127.0.0.1:8093
- API y carga de archivos: http://127.0.0.1:8092/docs
- Salud: http://127.0.0.1:8092/salud

La salud debe indicar el modo real y el catálogo activo. Confirma el estado local; la cuota del proveedor puede cambiar después.

## Cómo comprobar que funciona

`docker compose ps` debe mostrar los dos servicios sanos. En esta copia se importó una copia independiente de los 704 fragmentos existentes y se preparó su estructura sin embeddings nuevos. La [evidencia de migración](docs/mejora_estructura/migracion_indice.json) registra esa operación; un volumen nuevo sin esa importación debe recibir sus propios archivos.

Para cargar otro documento, usa `POST /documentos` desde la documentación de la API. Recibe un archivo por carga. La preparación se explica en [la guía de fuentes](docs/guia_preparacion_fuentes.md).

Las pruebas locales pueden ejecutarse con `python -m pytest -q` después de instalar `requirements-dev.txt`. Las cinco consultas breves de esta revisión se conservan en `docs/mejora_estructura/comprobacion_cinco.json`. No se ejecuta una evaluación grande con cada pregunta.

Los escenarios de las notas simuladas del curso necesitan un catálogo separado. No los ejecutes sobre el catálogo científico: su preparación añadiría esas notas al estudio.


Al cargar un archivo se ejecuta también una revisión local de estructura y acceso a apartados. Su resumen aparece como `revision_recuperacion`; puede repetirse con `docker compose exec -T api python -m servicio.revision_recuperacion`. Este control no consume llamadas al proveedor y no certifica las respuestas científicas. El procedimiento está en [la guía de catálogos](docs/procedimiento_catalogos.md).

Cada consulta aceptada guarda también su plan, candidatos, contexto enviado al modelo y respuesta. Lee el último resumen con `docker compose exec -T api python -m servicio.trazas`. La captura no añade llamadas al proveedor; su uso y límites están en [el diagnóstico de consultas](docs/diagnostico_consultas.md). El [control del bloque 41](docs/control_bloque41.md) mantiene identificada la versión conservada y lo que falta antes de entregar.

El modelo que redacta puede probarse por separado, sin cambiar la búsqueda ni reconstruir el catálogo. El [ensayo de generación](experimentos/generacion/README.md) explica la comparación con contextos guardados y cómo volver al modelo anterior. Una respuesta con formato válido todavía necesita revisión de su contenido científico.

En este equipo se habilitó Gemini 3.6 Flash solo para redactar, después de [comparar dos preguntas con el mismo contexto](docs/ensayo_gemini36_20261205.md). La búsqueda conserva Flash-Lite. Es una prueba local; el ejemplo `.env.example` mantiene `MODEL_RESPUESTA` vacío para permitir regresar al comportamiento anterior.

También se probó una [selección de evidencia para comparaciones](docs/seleccion_comparaciones_20261205.md), activada localmente con `RAG_COMPARACION_ASPECTOS=1`. Recuperó los pasajes de calibraciones que una consulta había omitido. El informe conserva las dos consultas reales, su control y los matices pendientes; el ejemplo mantiene la opción desactivada.

La revisión posterior [separa el objeto de la propiedad preguntada](docs/alcance_objeto_propiedad_20261205.md). Corrigió una atribución causal que usaba un pasaje de distancia para explicar metalicidad. En esa vuelta faltaban valores e incertidumbres de los estudios comparados.

El [ajuste de resultados completos](docs/resultados_comparados_20261205.md) conserva esos valores, sus incertidumbres y los estudios citados, también cuando aparecen en la introducción. Se comprobó que llegaron al contexto de una consulta real; su respuesta quedó pendiente porque el proveedor agotó el tiempo de espera. La consulta de control respondió correctamente. Estos ensayos siguen separados del registro del bloque 41.

El [ensayo de párrafos completos](docs/contexto_parrafos_20261205.md) compara esa selección con bloques literales del documento. Tiene contrato y pruebas parciales según la pauta del curso. Sigue desactivado: al repetir la consulta pendiente, el proveedor informó que se había agotado la cuota diaria. Las comprobaciones siguientes se hicieron con textos guardados y un proveedor falso.

La [revisión del 6 de diciembre](docs/reanudacion_rag_20261206.md) encontró fallos 503/504 al generar con `gemini-3.6-flash`. En un diagnóstico aislado, `gemini-3.5-flash-lite` respondió y permitió detectar una aclaración que la app estaba descartando. Esa pérdida de texto se corrigió. El ensayo de párrafos permanece desactivado tras una regresión en la comparación controlada; no se cambió el modelo activo por ese resultado.

## Cómo detener

```powershell
docker compose down
```

Se conserva el volumen. La opción `-v` lo elimina y no se usa para apagar conservando los documentos.

## Problemas frecuentes

- **Una bibliografía no tiene conteo.** Puede faltar la sección o no tener entradas delimitadas. El sistema informa que no dispone de un total fiable; no lo convierte en cero.
- **El índice anterior no tiene estructura.** Una carga idéntica puede preparar la estructura sin recalcular sus embeddings. Una versión diferente requiere actualizar el índice.
- **Una lista aparece parcial.** Se indica el número mostrado y el total. La lista de respuestas tiene un límite explícito para no llenar el chat con un documento entero.
- **Una sección completa es demasiado larga.** La app pide concretar la fuente o sección; no recorta el texto presentándolo como completo.
- **Error de cuota o conexión.** Se conserva el catálogo y se informa el fallo de disponibilidad. No significa que el artículo carezca del dato.
- **Puerto ocupado.** Revisa 8092 y 8093 antes de detener un proceso. Esta composición tiene nombre y volumen propios.

Todavía no hay historial de conversación, cuentas de usuario ni selector visual de catálogos. La estructura reconocida y una cita correcta no garantizan toda interpretación científica futura. Esta revisión se mantiene local, sin remoto ni push.
