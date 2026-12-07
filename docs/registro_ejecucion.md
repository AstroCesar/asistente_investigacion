# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-07 03:18:42 |
| Commit del código | e1e9f5f (sin cambios) |
| Python local (verificador) | 3.14.7 |
| Imágenes | asistente-investigacion/api:0.7-b41 (healthy), sha256:f75bc832a128eb48bf82182752b508514fc48959d65770e4be1ce7d1606e46cb (healthy) |
| Pausa entre escenarios | 5 segundos; fuera de la latencia HTTP |
| Comando de escenarios | `python ejecutar_escenarios.py --destino interfaz` |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz | real | contenedor interfaz de las imágenes indicadas en esta ejecución |
| API | real | contenedor api de las imágenes indicadas en esta ejecución |
| Carga de documentos | real | TXT y Markdown en índice persistente |
| Datos de prueba | simulado | plan_transito.txt y registro_sesion.md; notas de ensayo, no papers científicos |
| Recuperación | real | Chroma; palabras e identificadores combinados con embeddings |
| Modo de consulta | real | Gemini interpreta y responde con pasajes del catálogo persistente de Chroma |

## Resultados

- Escenarios: 14 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 339 pasan, 0 fallan, 3 omitidas.
- Verificador de ejecución: 5 de 5 comprobaciones cumplidas.
- Ajustes: 6 iteraciones, 5 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | pasa |
| E-07 | compuesta | pasa |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La interfaz y la API consultaron el catálogo `ensayo-b41` con Chroma y Gemini reales, usando Flash-Lite para preparar la búsqueda y redactar. Las dos corridas independientes cumplieron los 14 escenarios y el verificador dio 5/5. La pregunta compuesta usó las dos notas; la pregunta sobre una hora ausente mantuvo la abstención. Las medianas de las respuestas HTTP 200 fueron 3.79 y 3.79 segundos, sin sumar la pausa entre preguntas.

Las pruebas aisladas dieron 339 aprobadas, cero fallas y tres omitidas. En la preparación hubo una corrida de 10/14: algunas consultas buscaban identificadores de filas solo en títulos. Se conservó ese resultado y se corrigió la selección con pruebas de otros identificadores. Una generación posterior dio 13/14 y 14/14: el modelo reconocía un dato ausente, pero añadía una cita sobre otro atributo. Se hizo explícito ese estado en el contrato de salida, para presentar la abstención sin citas ajenas a lo preguntado. No se cambiaron las preguntas ni sus expectativas. También se actualizó el comprobador antiguo de imagen para admitir el archivo de dependencias del RAG.

## Qué no se probó

Las dos notas de esta ejecución son datos simulados, no observaciones astronómicas reales. La carga, la recuperación y el modelo sí fueron reales. El respaldo estuvo desactivado. Los tres contratos reales omitidos no recibieron la clave en las pruebas aisladas; el recorrido HTTP sí consultó al proveedor.

Estos 14 escenarios no evalúan todas las preguntas científicas sobre los tres papers y la tabla. La revisión anterior del código base conserva una consulta correcta y una comparación parcial; no se repitió aquí ni se transforma en un resultado aprobado. No se garantiza calcular extremos o estadísticas de toda una tabla con la recuperación por fragmentos. Tampoco se probó conversación con memoria ni varios usuarios simultáneos. El selector local de modelos está en otra copia y no intervino en esta ejecución. Sigue pendiente la lectura de este registro por un compañero.

## Siguiente paso

Pedir a un compañero que lea este registro sin ayuda y explique qué piezas fueron reales, cuáles fueron datos simulados y qué quedó sin probar.
