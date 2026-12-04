# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-04 22:22:38 |
| Commit del código | 50dc619 (sin cambios) |
| Python local (verificador) | 3.14.7 |
| Imágenes | asistente-investigacion/api:0.5-b41 (healthy), sha256:b4011926a47f32c959b521cf36cc073ac67afc41649a29248bede28dda919e77 (healthy) |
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
- Pruebas automáticas: 201 pasan, 0 fallan, 3 omitidas.
- Verificador de ejecución: 5 de 5 comprobaciones cumplidas.
- Ajustes: 4 iteraciones, 3 conservadas (ver docs/bitacora_ajustes.md).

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

La interfaz y la API consultaron el catálogo `ensayo-b41` con Chroma y Gemini reales. Las dos corridas independientes cumplieron los 14 escenarios; el verificador dio 5/5. Se respondió la pregunta compuesta con ambas fuentes y se mantuvo la abstención cuando la nota no contiene el dato. Las respuestas válidas tuvieron medianas de 6,56 y 7,88 segundos; la pausa entre preguntas se mide aparte.

La batería aislada dio 201 pruebas aprobadas, cero fallas y tres omitidas. Antes de fijar el código hubo corridas de 10/14 y 12/14, conservadas en la evidencia. El diagnóstico localizó una selección incompleta de fuentes; la corrección no cambió las preguntas ni sus expectativas. La bitácora describe esa preparación previa al commit; este registro conserva la comprobación posterior.

## Qué no se probó

Los datos de esta corrida son las dos notas simuladas de tránsito y sesión, no observaciones astronómicas reales. La carga, la recuperación y el modelo sí fueron reales. No se usó el modo de respaldo; siguió desactivado. Los tres contratos de modo real se omitieron en las pruebas aisladas porque no reciben la clave, mientras que el recorrido HTTP se midió con el proveedor.

No se repitió aquí la evaluación científica de los tres papers y la tabla después del cambio de selección de fuentes. Sus revisiones anteriores se conservan como antecedentes. Los 14 escenarios no garantizan toda pregunta futura ni prueban una conversación con memoria. Todavía falta que otra persona lea este nuevo registro y distinga las piezas reales, los datos simulados y estos límites.

## Siguiente paso

Pedir a un compañero que lea este registro sin ayuda y explique qué se ejecutó y qué quedó pendiente. Antes de incorporar esta revisión al trabajo principal, repetir la evaluación del catálogo científico y algunas preguntas nuevas. Conservar las respuestas fallidas y revisar sus pasajes, unidades y alcance. Después corresponde avanzar al Bloque 42 con los casos válidos, inválidos y de borde.
