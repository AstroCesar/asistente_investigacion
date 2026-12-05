# Bloque 41 y mejoras del proyecto

El objetivo indicado por el autor es entregar el lunes 7 de diciembre de 2026. El trabajo de este fin de semana mantiene el alcance de la actividad: una ejecución de extremo a extremo que se pueda identificar, comprobar y describir con sus límites.

## Versión conservada del curso

La carpeta `_cierre_b41_20261204_63e6070f` conserva el código medido `50dc619` y el registro confirmado en `7e7492b`. No tiene remoto. Su ejecución del 4 de diciembre dejó dos corridas de 14/14, verificador de ejecución 5/5 y registro 6/6, con 201 pruebas aprobadas y 3 omitidas. Esos son resultados de aquella versión y de sus dos notas simuladas, con recuperación y modelo reales.

El 5 de diciembre se volvió a comprobar el registro: 6/6. Las 30 pruebas del verificador también pasaron; provocan defectos en memoria y repositorios temporales para no alterar el registro conservado. El respaldo final de código y volumen del ensayo mantiene sus huellas SHA256 originales. Se guardó además otro bundle de esta versión antes de añadir las trazas al laboratorio.

Sigue pendiente la lectura de ese registro por un compañero sin ayuda del autor. Debe poder distinguir las piezas reales, los datos simulados y lo que no se probó. Esa revisión no se sustituye por un agente ni por los tests.

## Copia de mejora del RAG

La carpeta `_mejora_estructura_rag_20261204`, disponible en 8093, tiene su propia rama, imágenes y volumen. Conserva los tres papers y la tabla con 704 fragmentos. Las trazas de cada consulta ayudan a revisar las respuestas científicas; no sustituyen la evidencia del curso.

Una repetición satisfactoria no convierte en aprobadas las respuestas anteriores ni garantiza preguntas futuras. Tras revisar el alcance de objeto y propiedad, las últimas pruebas técnicas de esta copia son 299 aprobadas y 3 omitidas. No son las cifras del registro conservado del bloque 41. El candidato Gemini 3.8 permanece sin activar por errores del proveedor y demora; los resultados están en `docs/comparacion_generacion_20261205.md`. El ajuste de selección y sus dos consultas reales se describen en `docs/seleccion_comparaciones_20261205.md`. La revisión posterior y su cobertura pendiente se describen en `docs/alcance_objeto_propiedad_20261205.md`.

## Antes de entregar

La prueba posterior con Gemini 3.6 cambió solo la opción local de redacción del laboratorio. Respondió dos consultas de contexto fijo sin errores; no certifica todas las preguntas ni una ejecución completa del curso. Su registro está en `docs/ensayo_gemini36_20261205.md`. La versión conservada del bloque 41 sigue independiente.

1. Elegir qué versión se entregará. Las mejoras que no estén suficientemente comprobadas pueden seguir en el laboratorio.
2. Si se incorpora código nuevo a la entrega, confirmarlo y volver a ejecutar sus escenarios y `verificar_ejecucion.py`. Se necesita 5/5 antes de generar el registro.
3. Ejecutar `registrar_ejecucion.py` con ese código. No editar lo que está entre las marcas automáticas.
4. Releer las secciones **Qué se observó**, **Qué no se probó** y **Siguiente paso**, declarando lo real, simulado o de respaldo que se haya utilizado.
5. Comprobar `verificar_registro.py` en 6/6 y cerrar la segunda lectura del registro. Conservar bitácora, escenarios, scripts y la documentación de respaldo cuando corresponda.
6. Preparar el enlace del repositorio y las líneas de salida de ambos verificadores. Publicar solamente cuando el autor indique que corresponde.

Si se usa la versión ya conservada sin cambios de código, sus evidencias siguen asociadas a ese estado; no se copian al laboratorio ni se cambian sus cifras a mano. Antes de publicar se comprueba de nuevo que el repositorio entregado coincide con el código registrado.

## Volver atrás

Se conservaron bundles anteriores y posteriores a cada iteración, y copias independientes de los volúmenes. Para recuperar código se clona el bundle en una carpeta nueva. Para recuperar datos se utiliza un volumen nuevo, conservando el actual. No hace falta borrar el proyecto original, reescribir su historia ni eliminar volúmenes para regresar a una versión comprobada.

La ubicación del respaldo de la separación del modelo está en `modelo_respuesta_actual.json`, en la carpeta principal del curso. Los anteriores siguen identificados en `trazas_rag_actual.json` y `reranker_rag_actual.json`. Sus archivos de lectura y estado identifican las versiones y huellas. La configuración secreta se mantiene aparte y no forma parte de los bundles.
