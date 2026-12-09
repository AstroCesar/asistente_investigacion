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

Este registro corresponde al ensayo funcional del código 51d8329 sobre las dos notas simuladas. Las dos corridas finales, con veinte segundos de pausa entre escenarios, cumplieron 14/14 y el verificador de ejecución terminó en 5/5. Sus respuestas completas están en [la medición final](evidencia_b41/medicion_cierre.md). Esas son las corridas que sustentan las cifras de arriba; no certifican todas las funciones ni la calidad científica del catálogo de papers.

E-13 se abstuvo sin fuentes en ambas y E-07 conservó el intervalo y el filtro. Las expectativas se mantuvieron. El intento anterior con cinco segundos de pausa dio 13/14 y 14/14 por un 429 del proveedor en E-05; se conserva en [la medición de disponibilidad](evidencia_b41/revision_evidencia_429_20261207.md) y no se cuenta como un cierre aprobado. Las medianas de las consultas HTTP 200 finales fueron 16.2 y 15.1 segundos; excluyen la pausa. Espaciar la prueba no demuestra capacidad bajo carga ni elimina los límites del proveedor.

De las siete iteraciones de [la bitácora](bitacora_ajustes.md), se descartó la 3: la regla que trataba cualquier pregunta sobre A2 como una pregunta sobre el filtro hacía fallar el control de la hora ausente. Las otras seis, incluida la 7, se conservaron. Cinco mejoraron con el mismo denominador; la 2 añadió controles y cambió de doce a catorce escenarios.

El campo Imágenes de arriba contiene dos entradas, ordenadas por servicio:

| Servicio | Imagen identificada en la zona automática | Estado del contenedor en la ejecución |
|---|---|---|
| API | Primera entrada: asistente-investigacion/api:0.8-b41 | healthy |
| Interfaz | Segunda entrada: el identificador sha256 que comienza por f75bc832 | healthy |

Son dos contenedores distintos. Healthy describe su estado en aquella ejecución, no una propiedad de una imagen sin ejecutar.

## Qué no se probó

La tabla Componentes describe el recorrido HTTP registrado. En él fueron reales la interfaz, la API, la carga persistente, Chroma, Gemini y la revisión de evidencia; solo plan_transito.txt y registro_sesion.md eran datos simulados. No se usó respaldo.

La batería aislada es otra comprobación: pasó 363 pruebas, no tuvo fallas y omitió tres contratos que requieren proveedor real porque se ejecutó sin clave. Esas tres omisiones no describen las dos corridas HTTP, que sí usaron Gemini. Los dos ámbitos no se suman como una misma validación del proveedor.

Las ocho sondas de contexto fijo dieron 8/8, pero no sustituyen una evaluación completa de los tres papers y la tabla. Este cierre no certifica todas las interpretaciones científicas, operaciones sobre columnas completas ni atención simultánea a varios usuarios. El selector de modelos está en otra copia y no participó.

Se recibió la [constancia de lectura de un colega](lectura_companero_b41_20261209.md), con fecha y hora declaradas del 9 de diciembre de 2026 a las 15:00 UTC-03:00. Identificó las piezas reales, los datos simulados y los límites; sus seis observaciones motivaron estas aclaraciones manuales. No se le atribuyen nuevas ejecuciones ni una segunda lectura posterior. No se repitieron los escenarios ni la batería para esta actualización documental y la zona automática se conservó intacta.

## Siguiente paso

Publicar, con autorización del autor, la versión del cierre del Bloque 41 identificada por este registro.
