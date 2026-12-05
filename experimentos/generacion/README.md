# Comparación de modelos para redactar

Esta prueba cambia una sola pieza: el modelo que lee los pasajes y prepara la respuesta. La interpretación de la pregunta, la selección de tablas, la recuperación y los embeddings se mantienen. El reranker descartado no interviene.

**Estado actual: Gemini 3.6 habilitado como prueba local, solo para redactar.** Respondió las dos preguntas del ensayo en 13,5 y 10,5 segundos. Los resultados y límites están en [el ensayo de 3.6](../../docs/ensayo_gemini36_20261205.md).

Gemini 3.8 sigue sin activar: su comparación anterior tuvo tres errores del proveedor y una respuesta de 50,5 segundos. Ese resultado se conserva en [el primer informe](../../docs/comparacion_generacion_20261205.md).

## Cómo está separado

- `servicio/rag.py` prepara los fragmentos y valida la salida.
- `servicio/generacion.py` contiene la llamada a Google y el contrato de respuesta compartido. No abre el índice ni recupera documentos.
- `MODEL_NAME` controla la preparación de la búsqueda y la selección de tablas.
- `MODEL_RESPUESTA` controla solo la redacción. Si falta, está vacío o contiene espacios, utiliza `MODEL_NAME`.
- `EMBEDDING_MODEL` mantiene el modelo de vectores. Cambiar el modelo de respuesta no obliga a indexar de nuevo.

Solo se hace una llamada de redacción por respuesta. Si el modelo elegido falla, el error se informa; no se sustituye silenciosamente por otro modelo ni por la práctica simulada. La traza guarda el modelo solicitado y los parámetros de generación.

## Comparación pequeña

Se usan dos trazas reales ya guardadas: una pregunta sobre casos y límites de la evidencia, y otra sobre un dato con su método. Para cada una se envían exactamente la misma pregunta, instrucciones, fragmentos y esquema de respuesta a los dos modelos. El script comprueba las huellas de esas entradas. No repite la planificación, la búsqueda ni los embeddings.

Desde la raíz de esta copia, con las dependencias de `requirements-rag.txt` disponibles y la clave ya configurada en `.env`:

```powershell
$ensayo = Get-Content ..\modelo_respuesta_actual.json -Raw | ConvertFrom-Json
python experimentos/generacion/comparar.py --entradas $ensayo.respaldo --salida "$($ensayo.respaldo)\comparacion_nueva.json" --modelos gemini-3.5-flash-lite gemini-3.6-flash
```

`--solo-acceso` consulta las fichas de los modelos sin generar respuestas. `--solo casos_y_limites` permite repetir únicamente la pregunta problemática. `--repeticiones 2` alterna el orden de los modelos en la segunda vuelta. Usa otro nombre de salida para conservar los intentos anteriores.

Las trazas y respuestas completas permanecen en el respaldo local, fuera de Git. El informe conserva la versión devuelta por el proveedor, latencia, tokens, las entradas identificadas por sus huellas y todos los errores. No registra claves ni mensajes internos del SDK.

Se mantiene la temperatura en 0 y el mismo formato JSON. No se fuerza un nivel de razonamiento: se conservan los valores por defecto de cada modelo, que pueden ser diferentes. El cliente de la prueba permite 60 segundos y un intento por petición, mientras que la app mantiene su configuración habitual. Un 503 no demuestra mala comprensión; una estructura válida tampoco demuestra una respuesta correcta.

La revisión del contenido comprueba cobertura, atribución de cada cifra, validez de las citas y separación entre no detección y ausencia física. No basta con que aparezca el nombre de un objeto. El informe de resultados está en `docs/comparacion_generacion_20261205.md`.

## Elegir un modelo y volver atrás

La configuración siguiente muestra cómo elegir un candidato después de comprobarlo. No se recomienda activar 3.8 con los resultados actuales: la app mantiene 20 segundos por intento al proveedor y el ensayo no demuestra que el candidato pueda cumplir ese plazo.

Para usar un candidato ya comprobado, configura en el `.env` local:

```dotenv
MODEL_RESPUESTA=gemini-3.6-flash
```

Para regresar al comportamiento anterior:

```dotenv
MODEL_RESPUESTA=
```

Después recrea solo la API desde la raíz de esta copia:

```powershell
docker compose up -d --build --no-deps --wait api
```

Si habías definido `MODEL_RESPUESTA` en el entorno de PowerShell, esa variable tiene prioridad sobre `.env`. Retírala con `Remove-Item Env:MODEL_RESPUESTA -ErrorAction SilentlyContinue` antes de recrear la API.

El volumen y los documentos se conservan. El respaldo anterior contiene `codigo_previo.bundle`; para recuperar todo el código se clona ese bundle en una carpeta nueva. No se necesita borrar el trabajo actual, eliminar volúmenes ni modificar la versión conservada del bloque 41.

## Referencias del proveedor

- [Gemini 3.8 Flash](https://aistudio.google.com/docs/models/gemini-3.8-flash): modelo, salida estructurada y niveles de razonamiento.
- [Precios de Gemini](https://aistudio.google.com/docs/pricing): los tokens de razonamiento también pueden tener costo. La cuenta y su cuota determinan el acceso efectivo.

Esta comparación pequeña orienta una decisión. No certifica todas las preguntas ni sustituye la ejecución y el registro propios del bloque 41.
