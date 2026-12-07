# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-07 03:08:10 |
| Commit del código | e196a02 (sin cambios) |
| Python local (verificador) | 3.14.7 |
| Imágenes | asistente-investigacion/api:0.7-b41 (healthy), asistente-investigacion/interfaz:0.7-b41 (healthy) |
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

- Escenarios: 13 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 336 pasan, 0 fallan, 3 omitidas.
- Verificador de ejecución: 3 de 5 comprobaciones cumplidas.
- Ajustes: 5 iteraciones, 4 conservadas (ver docs/bitacora_ajustes.md).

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
| E-13 | control | falta 'No tengo información suficiente y verificada para responder esto.' en respuesta; fuentes ['registro_sesion.md']; esperadas [] |
| E-14 | control | pasa |
<!-- AUTO:FIN -->

## Qué se observó

La generación de este registro dio 13/14 en la primera corrida y 14/14 en la segunda, con verificador 3/5. En E-13 el modelo reconoció que faltaba la hora, pero citó el filtro de la toma. Se conserva el fallo: una cita sobre otro atributo no contesta la pregunta.

## Qué no se probó

Este registro documenta una ejecución que no cumple el cierre de la actividad. Las dos notas son datos simulados; la carga, Chroma y Gemini fueron reales, sin respaldo. No acredita la evaluación científica del catálogo ni la corrección posterior del contrato de abstención.

## Siguiente paso

Repetir los escenarios con el contrato de abstención explícito antes de generar un nuevo registro para la entrega.
