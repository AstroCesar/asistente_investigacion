# Cierre del Bloque 41

## Qué dejé en esta versión

Partí del RAG que conservé en 9e7b8e1 y mantuve Gemini 3.5 Flash-Lite para preparar las búsquedas y redactar. Dejé activa la selección por aspectos para las comparaciones y agregué una revisión de la evidencia antes de generar la respuesta.

Mantuve desactivada la ampliación experimental de párrafos. Los ensayos de respuesta por partes, citas por pasaje y el selector de modelos quedaron fuera del funcionamiento de esta entrega. La revisión previa también separa las partes de una pregunta, pero es un componente distinto.

## Qué comprobé

Confirmé el código antes de ejecutar el generador. El registro identifica la versión 51d8329, sin cambios pendientes al comenzar. Las dos corridas HTTP dieron 14/14 y el verificador de ejecución terminó en 5/5. La batería aislada dio 363 pruebas aprobadas y tres omitidas. Después de completar las notas manuales, el verificador del registro dio 6/6.

Guardé [el registro](registro_ejecucion.md) y [las respuestas de ambas corridas](evidencia_b41/medicion_cierre.md). Usé veinte segundos de pausa entre preguntas, que no cuentan como tiempo de respuesta.

También conservé [el intento anterior](evidencia_b41/revision_evidencia_429_20261207.md): dio 13/14 y 14/14 por un 429 del proveedor en E-05. No cambié los criterios para hacer pasar ese intento.

## Cómo cubrí lo que pide la actividad

El generador escribió la zona automática y completé mis observaciones debajo de su marca de fin. Dejé claro qué se ejecutó realmente y qué era simulado: usé la API, Chroma y Gemini reales con dos notas de ensayo, sin componente de respaldo.

Las pruebas del verificador trabajan con copias temporales. Comprueban que detecte una plantilla incompleta, código cambiado después de la ejecución y cifras que no coinciden.

En la preparación, la imagen de la API dio 6/6 y la revisión de entrega, 7/7. La comprobación de secretos dio 5/5 en cada imagen. Las ocho pruebas de contexto fijo de la revisión de evidencia también pasaron; el [informe del componente](revision_evidencia.md) explica qué cubren.

El catálogo científico está separado de las dos notas del curso. Tiene tres papers y una tabla. Conservé las evaluaciones anteriores, incluida una comparación que omitió un resultado disponible. El 14/14 de los escenarios no resuelve ese pendiente científico ni los cálculos sobre columnas completas.

## Lectura de mi colega

Le envié el registro a un colega de trabajo y guardé [su respuesta](lectura_companero_b41_20261209.md), fechada el 9 de diciembre de 2026 a las 15:00 UTC-03:00. Identificó las piezas reales, los datos simulados y lo que faltaba probar.

Con sus seis observaciones aclaré el ajuste descartado, las corridas que sustentan el cierre, la imagen de cada servicio y la diferencia entre pruebas aisladas y consultas HTTP. También precisé que esta prueba tiene un alcance funcional acotado.

Para esas aclaraciones y la revisión de lenguaje solo cambié mis notas. Conservé el código, el README, los escenarios, la bitácora, las mediciones y la zona automática. La lectura de mi colega fue sobre el registro original; no tengo una segunda constancia posterior.

El README quedó fijado antes de medir y conserva la referencia a la lectura que estaba pendiente entonces. Su respuesta y el cierre de ese paso están en este documento y en el registro.

## Copias que guardé

- _cierre_b41_20261204_63e6070f: cierre anterior, con su código y registro.
- _mejora_estructura_rag_20261204: laboratorio anterior, con su índice independiente.
- _experimento_modelos_gemini_20261207T023530Z: selector personal, separado de la entrega.
- _respaldo_pre_revision_evidencia_20261207T213003Z: código, README e índice previos al control nuevo, junto a las pruebas de esa revisión.

Conservé también respaldos fuera de la carpeta de trabajo. Para recuperar una versión, primero la probaría en una carpeta y un volumen nuevos. Puedo desactivar solo la revisión previa con RAG_VERIFICAR_EVIDENCIA=0 y recrear la API, sin borrar ni volver a indexar los documentos.

## Publicación y entrega

Publiqué la versión 05e62f3 en GitHub el 9 de diciembre. La lectura del Bloque 41 ya está registrada; la revisión del Bloque 38 queda como antecedente de aquella etapa.

El paso que sigue es enviar el enlace y los resultados en la plataforma del curso. Las mejoras posteriores del RAG las continuaré en una copia aparte.
