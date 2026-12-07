# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-07 03:29:32 |
| Commit del código | 19f3a84 (sin cambios) |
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
- Verificador de ejecución: 4 de 5 comprobaciones cumplidas.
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

La primera corrida cumplió 14/14 escenarios y la segunda 13/14. El verificador terminó en 4/5 porque los criterios no coincidieron entre corridas. E-13 volvió a reconocer que faltaba la hora, pero añadió una cita sobre el filtro: esa cita no contesta lo preguntado. Este registro documenta una candidata que todavía no cumple el cierre de la actividad.

Las pruebas aisladas dieron 339 aprobadas, cero fallas y tres omitidas. La selección de filas y el indicador de respuesta pasaron sus pruebas y comprobaciones previas de 14/14, pero la repetición posterior muestra que la abstención sigue siendo frágil. Las expectativas se conservaron. La imagen pasó 6/6, los Dockerfiles 7/7 cada uno y la revisión de entrega 7/7, con secretos 5/5 en ambas imágenes.

## Qué no se probó

Las dos notas son datos simulados, no observaciones astronómicas reales. La carga, Chroma y Gemini fueron reales; el respaldo estuvo desactivado. Los tres contratos reales omitidos no recibieron la clave en la batería aislada, mientras que las consultas HTTP sí usaron al proveedor.

Los escenarios no certifican todas las preguntas sobre los tres papers y la tabla. La comparación científica anterior conserva una respuesta parcial; tampoco se garantiza calcular extremos de una columna mediante fragmentos. El selector de modelos está en otra copia y no participó en esta ejecución. Sigue pendiente que un compañero lea el registro actual. El cierre anterior permanece intacto en su carpeta protegida.

## Siguiente paso

Estabilizar el contrato de abstención para que un dato ausente no conserve citas sobre otro atributo y volver a registrar la ejecución.
