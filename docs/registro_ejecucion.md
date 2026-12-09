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

Para este cierre probé el código 51d8329 con las dos notas de ensayo. En las dos corridas finales obtuve 14/14 y el verificador de ejecución terminó en 5/5. Dejé veinte segundos entre preguntas para espaciar las consultas al proveedor. Guardé las respuestas completas en [la medición final](evidencia_b41/medicion_cierre.md).

En E-13, la pregunta sobre una hora que las notas no informan, la app respondió sin inventar el dato y sin citar otro atributo. En E-07 reunió el intervalo y el filtro, con sus dos fuentes. Mantuve las preguntas y los resultados esperados.

Antes había probado una pausa de cinco segundos. Ese intento dio 13/14 y 14/14 porque el proveedor devolvió un 429 en E-05. Lo dejé guardado en [la medición anterior](evidencia_b41/revision_evidencia_429_20261207.md). El resultado final de este registro corresponde a las dos corridas con veinte segundos de pausa. Las medianas de respuesta fueron 16,2 y 15,1 segundos, sin contar esa espera.

De los siete ajustes de [la bitácora](bitacora_ajustes.md), conservé seis y descarté el número 3: tratar cualquier pregunta sobre A2 como una pregunta sobre su filtro hacía fallar el caso de la hora ausente. La iteración 7 sí quedó incorporada. La número 2 añadió controles y pasó de doce a catorce escenarios; por eso el verificador cuenta cinco mejoras con el mismo conjunto, aunque haya seis ajustes conservados.

En el campo Imágenes aparecen dos contenedores, en este orden:

| Servicio | Cómo aparece su imagen en el registro | Estado durante la prueba |
|---|---|---|
| API | asistente-investigacion/api:0.8-b41 | healthy |
| Interfaz | Identificador sha256 que comienza por f75bc832 | healthy |

Healthy era el estado de cada contenedor en esa ejecución.

## Qué no se probó

Usé la interfaz, la API, la carga persistente, Chroma, Gemini y la revisión de evidencia reales. Solo los datos de plan_transito.txt y registro_sesion.md eran simulados. No usé el componente de respaldo.

También ejecuté la batería aislada: pasaron 363 pruebas, ninguna falló y quedaron tres omitidas. Esos tres contratos necesitan una clave real y la batería se ejecutó sin ella. Las consultas HTTP de las dos corridas sí usaron Gemini.

Estas pruebas comprueban los catorce casos del curso. Todavía me falta una evaluación completa de las respuestas sobre los tres papers y la tabla. Las ocho pruebas con contexto fijo dieron 8/8, pero no cubren toda la búsqueda científica. Tampoco probé cálculos sobre columnas completas, varios usuarios a la vez ni capacidad bajo carga. El selector de modelos está en otra copia y no participó.

Le pasé el registro a un colega de trabajo. Me envió su [constancia de lectura](lectura_companero_b41_20261209.md), fechada el 9 de diciembre de 2026 a las 15:00 UTC-03:00, y aclaré los seis puntos que señaló. Su lectura fue sobre la versión anterior a estas aclaraciones. Para corregir mis notas no repetí las consultas al proveedor ni cambié la zona automática.

## Siguiente paso

Voy a entregar esta versión en la plataforma del curso, con el enlace del repositorio y los resultados de los dos verificadores.
