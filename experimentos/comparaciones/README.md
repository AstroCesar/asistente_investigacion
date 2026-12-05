# Repetir la selección sin gastar llamadas al modelo

Este ejecutor usa una traza real y las ventanas de las versiones activas. Comprueba primero que puede reconstruir exactamente los textos recibidos por el modelo y el ranking anterior. Después activa el selector por aspectos sobre los mismos candidatos y rankings. No llama al proveedor ni consulta Chroma.

Desde la raíz de esta copia, con las dependencias de desarrollo instaladas:

```powershell
$ensayo = Get-Content ..\comparacion_evidencias_actual.json -Raw | ConvertFrom-Json
python experimentos/comparaciones/ensayar_seleccion.py --entradas $ensayo.respaldo --salida "$($ensayo.respaldo)\seleccion_repetida.json"
```

Se necesitan `traza_metalicidades.json`, `traza_control.json` y `ventanas_documentos.json`, conservados fuera de Git. El archivo de salida contiene los contextos y las selecciones; sus textos pertenecen al catálogo del ensayo. No debe confundirse una reproducción con una consulta nueva desde la app.

Para otro catálogo o pregunta se preparan trazas y criterios de sus propios documentos. El selector del servicio no incorpora las respuestas de estos casos. El [informe](../../docs/seleccion_comparaciones_20261205.md) identifica lo que mejoró, los intentos descartados y las limitaciones que permanecen.

Para reproducir la revisión de objeto y propiedad, con una selección anterior ya capturada:

```powershell
$ensayo = Get-Content ..\alcance_rag_actual.json -Raw | ConvertFrom-Json
python experimentos/comparaciones/ensayar_seleccion.py --entradas $ensayo.respaldo --salida "$($ensayo.respaldo)\alcance_repetido.json" --trazas traza_objeto_propiedad.json traza_control.json --baseline-capturada
```

`--baseline-capturada` conserva como referencia la selección real de aquella versión. Siempre se comprueba que reconstruye los textos originales; no afirma que el ranking nuevo reproduzca el algoritmo antiguo. El [informe de alcance](../../docs/alcance_objeto_propiedad_20261205.md) registra los cambios y la cobertura pendiente.

## Resultados e incertidumbres

La vuelta siguiente conserva los pares de valor e incertidumbre junto a su atribución. Se puede repetir la selección con las dos trazas guardadas, sin consultar al proveedor:

```powershell
$ensayo = Get-Content ..\resultados_rag_actual.json -Raw | ConvertFrom-Json
python experimentos/comparaciones/ensayar_seleccion.py --entradas $ensayo.respaldo --salida "$($ensayo.respaldo)\resultados_repetidos.json" --trazas traza_resultados.json traza_control.json --baseline-capturada
```

Los criterios sobre valores concretos pertenecen a la revisión de estos documentos; no están incorporados en el selector. El [informe de resultados](../../docs/resultados_comparados_20261205.md) distingue la selección comprobada de la respuesta que no pudo completar el proveedor.

## Contexto por párrafos

Se conservan la selección y los embeddings anteriores. El ensayo intenta recuperar el párrafo literal de cada pasaje, con su fuente, versión y apartado. No genera texto ni respuestas:

```powershell
$ensayo = Get-Content ..\parrafos_rag_actual.json -Raw | ConvertFrom-Json
python experimentos/comparaciones/ensayar_parrafos.py --entradas $ensayo.respaldo --salida "$($ensayo.respaldo)\parrafos_repetidos.json"
```

Necesita `estructuras.json`, `ventanas_documentos.json` y `trazas_anteriores.jsonl`, conservados en ese respaldo. La reproducción comprueba primero el contexto anterior y después las ubicaciones literales de los párrafos. No equivale a probar la respuesta científica del modelo. La opción `RAG_CONTEXTO_PARRAFOS` permanece en `0` hasta esa prueba.
