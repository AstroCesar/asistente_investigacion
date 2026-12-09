# Bloque 41 y versión preparada

La versión parte del RAG conservado en `9e7b8e1`, con Gemini 3.5 Flash-Lite para preparar la búsqueda y la respuesta. Conserva la comparación por aspectos y añade una revisión previa de evidencia, separada de la redacción. Se puede desactivar sin volver a indexar los documentos.

La ampliación experimental de párrafos sigue desactivada. Los experimentos anteriores de respuesta por partes y citas por pasaje, y el selector personal de modelos, quedan fuera de esta entrega. Dividir la pregunta para comprobar el respaldo no activa esos experimentos.

## Resultado medido

El generador identificó el código `51d8329` sin cambios pendientes. Dos corridas HTTP independientes cumplieron 14/14; el verificador de ejecución dio 5/5. Las pruebas aisladas dieron 363 aprobadas y 3 omitidas. El registro, con sus notas actualizadas, pasó 6/6. El [documento generado](registro_ejecucion.md) y [las respuestas completas](evidencia_b41/medicion_cierre.md) conservan los hechos de esa ejecución.

La pausa entre preguntas fue de veinte segundos y se excluyó de la latencia HTTP. El [intento con cinco segundos](evidencia_b41/revision_evidencia_429_20261207.md) terminó con 13/14 y 14/14 por un 429 del proveedor en E-05; no se borró ni se convirtió en aprobado. Los criterios de los escenarios se mantuvieron.

## Correspondencia con la actividad

El código y la bitácora se confirmaron antes de generar. La zona automática se escribió con el generador y las notas se completaron debajo de su marca de fin. La tabla distingue las dos notas simuladas de la API, Chroma, Gemini y la revisión reales; no se usó respaldo. Las pruebas del verificador provocan una plantilla incompleta, cambios posteriores del código y cifras alteradas en copias temporales.

La imagen de la API pasó 6/6 en la preparación y la revisión de entrega dio 7/7, con secretos 5/5 en ambas imágenes. Los ocho ensayos reales de contexto fijo comprobaron datos presentes, ausentes, parciales y una no detección explícita. Su [informe](revision_evidencia.md) mantiene el alcance de esa comprobación.

El catálogo científico es distinto del ensayo: contiene tres papers y una tabla. Las pruebas anteriores conservan sus límites, incluida una comparación que omitió un resultado disponible. El cierre del curso no demuestra que toda consulta científica ni los cálculos de columnas completas estén resueltos.

## Copias que se conservan

- `_cierre_b41_20261204_63e6070f`: cierre anterior, con su código y registro originales.
- `_mejora_estructura_rag_20261204`: laboratorio anterior y su índice independiente.
- `_experimento_modelos_gemini_20261207T023530Z`: selector personal, separado de la entrega y sin remoto.
- `_respaldo_pre_revision_evidencia_20261207T213003Z`: código, README e índice anteriores al control nuevo, junto a las pruebas de esta revisión.

Para volver atrás se recupera una carpeta y un volumen nuevos. También se puede desactivar únicamente la revisión con `RAG_VERIFICAR_EVIDENCIA=0` y recrear la API. No se modificó el proyecto original ni se borró su catálogo.

## Lectura del registro y publicación

La [constancia recibida del colega](lectura_companero_b41_20261209.md) declara lectura el 9 de diciembre de 2026 a las 15:00 UTC-03:00. Identificó las piezas reales, las dos notas simuladas y los límites del ensayo. Se conservaron sus seis observaciones y se incorporaron aclaraciones en las notas manuales: iteración descartada, corridas finales, imágenes por servicio, pruebas aisladas frente a consultas HTTP y alcance funcional.

La zona automática, el código, el README, los escenarios, la bitácora y los datos medidos se conservaron. El README fijado antes de medir mantiene la referencia a aquella lectura pendiente; su recepción y sus observaciones se documentan aquí y en el registro. Esta actualización documental no atribuye al colega nuevas ejecuciones ni una segunda lectura posterior.

La lectura requerida del Bloque 41 queda registrada. La revisión del Bloque 38 no se usó como sustituto. Falta publicar la versión elegida cuando el autor lo autorice y realizar la entrega en la plataforma. No se hizo push.
