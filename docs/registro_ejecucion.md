# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-07 22:16:12 |
| Commit del código | 92ccedf (sin cambios) |
| Python local (verificador) | 3.14.7 |
| Imágenes | asistente-investigacion/api:0.8-b41 (healthy), sha256:f75bc832a128eb48bf82182752b508514fc48959d65770e4be1ce7d1606e46cb (healthy) |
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
| Revisión de evidencia | real | Gemini revisa las partes de la pregunta antes de redactar; la aplicación valida sus referencias |
| Modo de consulta | real | Gemini interpreta y responde con pasajes del catálogo persistente de Chroma |

## Resultados

- Escenarios: 13 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 363 pasan, 0 fallan, 3 omitidas.
- Verificador de ejecución: 3 de 5 comprobaciones cumplidas.
- Ajustes: 7 iteraciones, 6 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | HTTP 503; esperado 200; falta respuesta de texto; fuentes no es una lista de textos |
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

Las corridas dieron 13/14 y 14/14; el verificador quedó en 3/5. E-13 se abstuvo sin citas en ambas. El único fallo fue E-05: el proveedor devolvió 429 por límite de consultas y la API lo comunicó como HTTP 503. La segunda corrida respondió ese caso correctamente. Las 363 pruebas aisladas pasaron, con tres contratos reales omitidos. Este intento no cumple el cierre y se conserva completo.

## Qué no se probó

Las dos notas son datos simulados. La API, Chroma, Gemini y la revisión de evidencia son reales; no se usó respaldo. Los contratos reales omitidos no recibieron clave en la batería aislada. Este recorrido no certifica todas las consultas sobre los tres papers y la tabla, ni operaciones completas sobre columnas. Falta la lectura del registro actual por un compañero.

## Siguiente paso

Repetir una sola vez el recorrido con veinte segundos entre preguntas, conservando el código, las expectativas y este intento por límite del proveedor.
