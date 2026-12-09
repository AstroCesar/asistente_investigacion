# Revisión de evidencia antes de redactar

Comprobación del 7 de diciembre de 2026: dos corridas de 14/14, ejecución 5/5 y registro 6/6 en el código `51d8329`. La zona automática conserva la versión y sus componentes efectivos.

## Contrato

`servicio/revision_evidencia.py` recibe la pregunta y exactamente el contexto preparado para el modelo. Usa `MODEL_NAME` para revisar por separado cada petición. Devuelve partes de la pregunta con estado `respaldada` o `sin_respaldo` y números de fragmentos. No redacta la respuesta.

La aplicación comprueba que las partes provengan de la pregunta y que las referencias existan. Calcula el estado global: suficiente, parcial o insuficiente. Sin partes respaldadas, no llama al redactor y presenta la abstención sin fuentes. Con respaldo, entrega solo los fragmentos aprobados y conserva sus números originales; una cita posterior fuera de ese conjunto se rechaza como error del contrato.

La decisión semántica sigue usando un modelo y puede equivocarse. Esta revisión no demuestra automáticamente que cada afirmación sea correcta ni resuelve operaciones numéricas de tablas completas. Se conservan las respuestas parciales y las no detecciones explícitas como casos distintos de un dato ausente.

## Activación y vuelta atrás

`RAG_VERIFICAR_EVIDENCIA=1` activa el componente en la API real. `0` conserva el recorrido anterior. No cambia los documentos, sus embeddings ni el catálogo. Los conteos y esquemas resueltos localmente no pasan por este componente.

La revisión usa el modelo de búsqueda; la redacción sigue usando `MODEL_RESPUESTA`. Cuando hay respaldo, agrega una solicitud al proveedor. Cuando no hay respaldo, sustituye a la generación que se omite. Los fallos de conexión o formato se propagan como errores técnicos, sin convertirlos en falta de información ni usar otro modelo en silencio.

## Plan de pruebas

El componente se prueba en `tests/parciales/test_revision_evidencia.py`, sin red, Docker ni clave. Se comprueban: dato presente, atributo ausente en un objeto conocido, pregunta compuesta con respaldo parcial, negativa documentada, referencias inexistentes, cambio de pregunta, errores del proveedor, citas rechazadas y opción desactivada. La prueba de contrato comprueba la forma y los estados coherentes. Después se ensaya el defecto de retirar la validación del rango de referencias.

La prueba real debe incluir un dato presente, uno ausente y uno parcial, y luego los escenarios originales del curso. Las expectativas se mantienen. Solo se conserva el componente si la evidencia muestra mejora sin perder los casos que ya funcionaban.

## Comprobación inicial

Las pruebas aisladas del componente y su integración pasaron; la batería completa dio 359 aprobadas y 3 omitidas. El defecto de retirar el control del rango de referencias se detectó en una copia.

Se fijaron ocho sondas antes de consultar al proveedor, sin búsqueda ni embeddings nuevos. Las ocho pasaron: tres repeticiones de la hora ausente, el filtro presente, la pregunta compuesta de intervalo y filtro, un sensor con temperatura pero sin voltaje, una no detección explícita y dos filas reales de la tabla científica con un error ausente. Los tres primeros casos no llamaron al redactor y devolvieron la abstención sin fuentes. La pregunta parcial conservó el valor disponible y declaró el atributo ausente.

Son resultados de contextos fijos y no sustituyen los escenarios por HTTP ni una evaluación completa del catálogo. El [plan fijado antes del ensayo](evaluaciones/revision_evidencia_20261207/plan.json) y los [resultados completos](evaluaciones/revision_evidencia_20261207/resultados.json) conservan las ocho sondas. Las trazas originales permanecen en el respaldo local `_respaldo_pre_revision_evidencia_20261207T213003Z`. El componente no se da por estabilizado hasta comprobar la repetición del recorrido completo.

## Preparación del cierre

La imagen `asistente-investigacion/api:0.8-b41` pasó sus seis comprobaciones. Los archivos, configuración y secretos dieron 7/7 en el verificador de entrega, con 5/5 de secretos en cada imagen. La [ejecución previa](evaluaciones/revision_evidencia_20261207/ejecucion_previa.json) dio 14/14 en ambas corridas y verificador 5/5. La bitácora se actualizó y confirmó antes de generar el registro definitivo. El generador comprobará la opción activa en el contenedor y declarará el componente en su tabla automática.

## Resultado del cierre

El generador volvió a ejecutar la batería aislada y dos corridas HTTP independientes: 363 pruebas pasaron, tres contratos reales quedaron omitidos y los dos recorridos dieron 14/14. El verificador de ejecución terminó en 5/5 y el registro en 6/6. E-13 se abstuvo sin fuentes en ambas corridas. Se usaron veinte segundos entre preguntas, fuera de la latencia HTTP. El [intento anterior](evidencia_b41/revision_evidencia_429_20261207.md), con cinco segundos, encontró un 429 del proveedor y se conserva. El [registro](registro_ejecucion.md) explica qué fue real y qué no se probó. La [lectura recibida el 9 de diciembre](lectura_companero_b41_20261209.md) y las aclaraciones posteriores están documentadas por separado; no constituyen una nueva ejecución.
