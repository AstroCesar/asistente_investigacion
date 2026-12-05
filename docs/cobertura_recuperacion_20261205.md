# Cobertura de preguntas con varios requisitos

El trabajo se hizo en la copia local de 8093, partiendo de `b49aa24`. Antes de editar se guardó `codigo_previo.bundle` en `_respaldo_pre_cobertura_20261205_d4b0f3d6`. El índice se conserva en el respaldo anterior, con cuatro documentos y 704 fragmentos. No se cambiaron los papers ni sus embeddings.

## Cambios conservados

El plan de búsqueda incorpora hasta tres necesidades de evidencia. Se preparan en la llamada existente al planificador. Cada necesidad debe conservar el tema de la pregunta; el código descarta reformulaciones que añadan números no presentes en ella. Las consultas de cada parte se envían juntas al proveedor de embeddings. Esto puede aumentar los textos de consulta de tres a seis; no significa que el uso del proveedor sea gratuito.

La selección reserva espacio para esas necesidades dentro del presupuesto existente. Cuando se busca ausencia o evidencia débil, considera si el tema y la negación aparecen en la misma frase. Las equivalencias de siglas siguen perteneciendo a cada documento. Este reconocimiento es una ayuda léxica, no un análisis completo de la negación.

Para completar un hallazgo se buscan identificadores que aparezcan en el propio pasaje, dentro de la misma fuente candidata. Las direcciones de los enlaces no se usan como identificadores. Se priorizan restricciones cercanas al objeto y referencias a muestras reducidas frente a descripciones generales. No hay nombres de cúmulos ni respuestas científicas escritas en este mecanismo.

Los focos que se entregan al modelo son texto literal de los pasajes. Se usan solamente si pertenecen al original, comprobando espacios equivalentes. Las tablas y los fragmentos sin un foco válido mantienen su texto. Las citas de la respuesta conservan el pasaje original completo. Aun siendo literal, un recorte puede omitir contexto útil: debe revisarse su pertinencia.

Para preguntas que enumeran casos, el modelo puede devolver una observación, alcance, límites y evidencias por caso, además de una aclaración general. La aplicación presenta los casos que tienen referencias válidas y conserva la aclaración. Esto no comprueba automáticamente que una afirmación esté respaldada: validar el número de una cita no equivale a validar su contenido.

## Qué se comprobó

La pregunta de partida es la compartida por el autor sobre evidencia débil o falta de detección de poblaciones múltiples. La petición original no guardó todo su contexto. El diagnóstico previo es una reproducción, no una recuperación de aquella petición.

Se conservaron los ensayos intermedios, incluidos los fallidos. Separar necesidades por sí solo no bastó: la primera captura perdió los tres contenidos esperados. El reconocimiento de excepciones recuperó los casos, pero la ampliación eligió primero información de posición en lugar del tamaño de muestra. Se corrigió esa elección distinguiendo una cantidad pequeña de mediciones de expresiones como «pocos grados».

La [selección local final](cobertura_20261205/seleccion_local_final.json), con consultas y rankings guardados, recupera:

- La excepción de NGC 6717.
- El pasaje con sus dos miembros de alta relación señal/ruido, ambos de primera población.
- La mención de Ruprecht 106 como posible caso sin poblaciones múltiples.

La [reproducción con plan y rankings fijados](cobertura_20261205/reproduccion_final.json) llevó esos tres contenidos al generador. Se reutilizaron los rankings reales capturados; no se hicieron nuevas llamadas de planificación ni embeddings en esa repetición. El generador siguió mezclando indicadores y omitió un caso. Es una respuesta parcial.

La [comparación con focos literales](cobertura_20261205/respuesta_contexto_enfocado.json) sí enumeró NGC 6717 y Ruprecht 106, e incluyó la muestra de dos estrellas. Esa comparación reutilizó el contexto fijado; no fue una nueva petición normal desde la interfaz.

La [última petición normal desde 8093](cobertura_20261205/prueba_interfaz_final.json), sin fijar el plan, terminó en HTTP 200, pero volvió a mencionar solo NGC 6717 y no precisó las dos estrellas. Conservó la distinción entre no detectar e inexistencia. **El caso científico completo sigue parcial: el recorrido normal todavía no es estable.** No se considera resuelto por el resultado de la comparación controlada.

Los ensayos donde se impidió generar por falta de contexto están marcados con `generaciones_respuesta: 0`; su abstención de prueba no es una nueva respuesta científica del proveedor.

## Pruebas y alcance

Las [pruebas locales](cobertura_20261205/pruebas_locales.md) dieron 252 aprobadas y 3 omitidas. Incluyen documentos de sensores inventados, aislamiento de fuentes, conservación de requisitos, validación de números, negaciones sobre otro fenómeno, citas por caso, preservación de aclaraciones y focos que no alteran los valores originales.

La revisión local automática de cada nueva carga sigue disponible. Este ajuste se aplica a las consultas de cualquier catálogo compatible y no exige preparar respuestas por nombre de objeto. La revisión mecánica de cargas no certifica la respuesta científica ni sustituye preguntas independientes.

El cierre B41 y el proyecto original se conservan aparte. Sus mediciones no se trasladan a este código. El trabajo siguiente debe atender la estabilidad de la selección y la interpretación con contexto conocido, antes de declarar aprobada la consulta completa. No se cambió el modelo ni se publicó nada en GitHub.
