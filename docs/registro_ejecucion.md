# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-07 22:34:37 |
| Commit del código | 51d8329 (sin cambios) |
| Python local (verificador) | 3.14.7 |
| Imágenes | asistente-investigacion/api:0.8-b41 (healthy), sha256:f75bc832a128eb48bf82182752b508514fc48959d65770e4be1ce7d1606e46cb (healthy) |
| Pausa entre escenarios | 20 segundos; fuera de la latencia HTTP |
| Comando de escenarios | `python ejecutar_escenarios.py --destino interfaz` |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz | real | contenedor interfaz de las imágenes indicadas en esta ejecución |
| API | real | contenedor api de las imágenes indicadas en esta ejecución |
| Carga de documentos | real | TXT y Markdown en índice persistente |
| Datos de prueba | simulado | plan_transito.txt y registro_sesion.md; notas de ensayo, no papers científicos |
| Recuperación | real | Chroma; palabras e identificadores combinados con embeddings |
| Revisión de evidencia | real | Gemini revisa las partes de la pregunta antes de redactar; la aplicación valida sus referencias |
| Modo de consulta | real | Gemini interpreta y responde con pasajes del catálogo persistente de Chroma |

## Resultados

- Escenarios: 14 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 363 pasan, 0 fallan, 3 omitidas.
- Verificador de ejecución: 5 de 5 comprobaciones cumplidas.
- Ajustes: 7 iteraciones, 6 conservadas (ver docs/bitacora_ajustes.md).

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

Las dos corridas cumplieron 14/14 y el verificador de ejecución terminó en 5/5. E-13 se abstuvo sin fuentes en ambas; la pregunta compuesta E-07 conservó el intervalo y el filtro. Las expectativas son las mismas. La batería aislada dio 363 pruebas aprobadas, ninguna falla y 3 omitidas.

Las consultas HTTP 200 tuvieron medianas de 16.2 y 15.1 segundos. Esas medidas incluyen las llamadas del recorrido y excluyen la pausa de veinte segundos entre preguntas. Con cinco segundos de pausa, el intento anterior dio 13/14 y 14/14 por un 429 del proveedor en E-05; se conserva completo en [la medición de disponibilidad](evidencia_b41/revision_evidencia_429_20261207.md). Espaciar la prueba no demuestra capacidad bajo carga ni elimina los límites del proveedor.

## Qué no se probó

Se usaron dos notas simuladas en el catálogo de ensayo. La carga, Chroma, Gemini y la revisión de evidencia fueron reales; no se usó respaldo. Los tres contratos reales omitidos no recibieron clave en la batería aislada, mientras que las consultas HTTP sí usaron al proveedor.

Las ocho sondas de contexto fijo dieron 8/8, pero no sustituyen una evaluación completa de los tres papers y la tabla. Este cierre no certifica todas las interpretaciones científicas, operaciones sobre columnas completas ni atención simultánea a varios usuarios. El selector de modelos está en otra copia y no participó. Sigue pendiente la lectura del registro actual por un compañero; la revisión del bloque 38 no la sustituye.

## Siguiente paso

Pedir a un compañero que lea este registro sin ayuda y explique qué piezas fueron reales, qué datos eran simulados y qué quedó sin probar.
