# Prototipo de reranker local

Esta carpeta contiene un ensayo separado de la app. Usa los pesos ONNX de `ms-marco-MultiBERT-L-12` distribuidos por FlashRank. Se ejecuta con las dependencias de ONNX Runtime, tokenizers y NumPy que ya contiene la imagen del RAG. No instala FlashRank ni modifica los embeddings.

**Estado: no integrado.** En las dos preguntas de referencia, la selección actual conservó más evidencia. Los resultados y la decisión están en [el informe](../../docs/ensayo_reranker_20261205.md).

## Datos del ensayo

Se guardaron las trazas de dos preguntas y el texto de las versiones activas. El registro completo permanece en el respaldo local, no en Git. `casos.json` contiene los pasajes que se comprobaron; sus expectativas corresponden a ese catálogo científico. Para evaluar otro catálogo hay que preparar criterios de sus documentos, sin añadir respuestas al algoritmo.

`comparar.py` forma un pool de hasta 60 candidatos por pregunta, que incluye la selección actual. Tanto el método actual como el reranker eligen sobre ese mismo pool. Se conserva además la selección del recorrido original. El reranker ordena globalmente y mantiene el mismo número de candidatos finales que el método actual; no conserva sus cuotas por fuente. Esta diferencia es parte de la política evaluada, no un cambio de documentos ni de presupuesto final.

La cobertura se mide en el contexto que se prepararía para el modelo, con resúmenes, vecinos y focos literales. Se comprueban pasajes conocidos mediante patrones; no es una evaluación exhaustiva de relevancia ni de respuestas científicas. No se generaron respuestas nuevas para comparar las selecciones.

## Modelo verificable

El modelo se obtiene desde una revisión fijada del repositorio del autor. Se comprueba el SHA256 del ZIP antes de extraerlo. Los pesos permanecen fuera de Git:

```powershell
python experimentos/reranker/descargar_modelo.py --destino D:\Proyectos\Curso_Skillnest_IA\_modelos_reranker_locales
```

El ejecutor de la comparación no descarga archivos. El tokenizador JSON distribuido con este modelo tiene un vocabulario incompatible; el cargador compara los identificadores con `vocab.txt` y reconstruye el tokenizador BERT cuando es necesario. Si el vocabulario no coincide con la configuración del modelo, la carga falla.

Los pasajes largos se dividen en ventanas literales con solapamiento, dentro del límite de 512 tokens del modelo. Se usa la puntuación máxima de sus ventanas para ordenar el pasaje original. Las puntuaciones indican relevancia para ese modelo; no expresan certeza científica.

## Repetir la comparación local

Las entradas son `traza_problema.json`, `traza_control.json` y `ventanas_documentos.json`. Su carpeta está indicada en `reranker_rag_actual.json`, fuera del repositorio. Las trazas se obtienen con el diagnóstico de consultas. Para exportar el texto actual sin nuevas llamadas de embeddings, desde la raíz de esta copia puede ejecutarse:

```powershell
Get-Content -Raw experimentos/reranker/exportar_ventanas.py | docker compose exec -T api python - | Set-Content -Encoding utf8 ventanas_documentos.json
```

El texto y las versiones exportadas deben corresponder a las trazas. Conserva esas entradas en una carpeta local que no se añada a Git. Para reproducir nuestro ensayo con sus entradas ya guardadas, desde la carpeta principal del curso:

```powershell
$ensayo = Get-Content reranker_rag_actual.json -Raw | ConvertFrom-Json
$codigo = Join-Path $PWD '_mejora_estructura_rag_20261204\experimentos\reranker'
$modelos = Join-Path $PWD '_modelos_reranker_locales'
$salida = Join-Path $PWD '_mejora_estructura_rag_20261204\docs\reranker_20261205'
docker run --rm --network none --cpus 4 --memory 2g --mount "type=bind,source=$codigo,target=/experimento,readonly" --mount "type=bind,source=$($ensayo.respaldo),target=/datos,readonly" --mount "type=bind,source=$modelos,target=/modelos,readonly" --mount "type=bind,source=$salida,target=/salida" -e PYTHONPATH=/app:/experimento asistente-investigacion/api:0.6-estructura python /experimento/comparar.py --entradas /datos --modelos /modelos --salida /salida/nueva_comparacion.json
```

La comparación se ejecuta sin red, sin clave del proveedor y sin montar el índice de la app. Sus entradas y pesos son de solo lectura. Los informes guardan las trazas de origen, sus huellas, las puntuaciones, las ventanas evaluadas y los criterios localizados.

## Fuentes y atribución

- [FlashRank, de Prithivi Da](https://github.com/PrithivirajDamodaran/FlashRank): descripción de los modelos y ejecución de reranking con ONNX.
- [Archivos del modelo en la revisión utilizada](https://huggingface.co/prithivida/flashrank/tree/4ff30d6163a07ff49500df0cb461bcace1394493): el repositorio de los modelos declara licencia CC-BY-SA-4.0.
- SHA256 del ZIP: `2c8ae5542f1538e355e9f295d349fc030b5cf7d398c8728c362f0e5129776971`.

Esta prueba no cambia el modelo de generación de Gemini, los documentos, el registro del bloque 41 ni la app disponible en 8093.
