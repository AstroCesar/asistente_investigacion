# Bloque 41 y versión preparada

Esta entrega parte del RAG conservado en `9e7b8e1`, con Gemini 3.5 Flash-Lite para la búsqueda y la respuesta. Mantiene la comparación por aspectos y deja desactivada la ampliación experimental de párrafos. La respuesta por partes, las citas experimentales por pasaje y el selector local de modelos no forman parte de esta versión.

## Estado actual

La última generación dio 14/14 y 13/14, con verificador 4/5: la candidata todavía no está lista para publicar. El fallo intermitente de abstención en E-13 se conserva en el registro. La revisión de archivos y secretos dio 7/7; no sustituye el cierre de ejecución.

## Qué se comprobó ahora

El código medido y las imágenes están identificados en [el registro de ejecución](registro_ejecucion.md). El registro se generó de nuevo después de confirmar el código; no se trasladaron las cifras del cierre anterior. Sus dos corridas HTTP independientes usan 14 escenarios, dos notas simuladas y recuperación y modelo reales. La bitácora conserva las fallas de preparación y el cambio de selección de filas.

Las pruebas del registro provocan plantillas incompletas, cambios de código confirmados y cifras alteradas en repositorios temporales. No se dañó el registro conservado para hacer esas comprobaciones. La revisión de secretos se hace sobre ambas imágenes.

El catálogo científico es distinto del ensayo: contiene tres papers y una tabla. Sus pruebas anteriores se conservan con sus límites, incluida una comparación que omitió un resultado disponible. Las pruebas del curso no certifican todas las consultas científicas ni cálculos completos sobre tablas.

## Copias que se conservan

- `_cierre_b41_20261204_63e6070f`: cierre anterior, código `50dc619` y registro de aquel estado. Sigue intacto.
- `_mejora_estructura_rag_20261204`: laboratorio anterior, con su aplicación y volumen independientes.
- `_experimento_modelos_gemini_20261207T023530Z`: selector personal en 8095; no tiene remoto y no se incorpora a la entrega.

Se guardaron bundles del código y una copia del índice antes de preparar esta entrega. Para volver atrás se recuperan en una carpeta y un volumen nuevos; no hace falta borrar el proyecto original ni su catálogo.

## Pendiente antes de cerrar la actividad

Falta estabilizar E-13 y volver a generar un registro que dé 5/5 y 6/6. También falta la lectura del registro actual por un compañero sin ayuda. La revisión del bloque 38 no la sustituye. Una vez realizada, se registra su resultado real. La publicación queda a decisión del autor; esta preparación local no hizo push.
