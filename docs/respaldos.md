# Modos de consulta y componente de respaldo

En la ruta real integré la carga persistente de TXT y Markdown, la recuperación con Chroma y el cliente de Gemini. Mantuve las reglas de práctica para los modos simulado y de respaldo.

## Qué usé en el cierre

| Pieza | Cómo se ejecutó | Qué comprobé con ella |
|---|---|---|
| API e interfaz | Contenedores reales | Peticiones HTTP y comunicación entre servicios. |
| Carga e índice | Fragmentos, embeddings y Chroma persistente | Guardado de las fuentes en el catálogo activo. |
| Preparación y respuesta | Cliente real de Gemini | Interpretación de la pregunta y respuesta con los pasajes recuperados. |
| Revisión de evidencia | Gemini revisa las partes; la aplicación comprueba las referencias | Datos respaldados, respuestas parciales y ausencia de información. |
| Datos de ensayo | Dos notas simuladas | Los escenarios funcionales del curso. |
| Papers y tabla | Catálogo de ejemplo separado | Se revisaron aparte; no son las fuentes de los catorce escenarios. |

Para el cierre usé el modo real con el respaldo desactivado. El generador dejó ese modo en la tabla de componentes del [registro](registro_ejecucion.md).

## Para qué conservé el respaldo

Dejé ModeloRespaldo como opción cuando el cliente real no puede iniciarse. Usa las reglas de práctica: responder(pregunta) devuelve texto y fuentes, y se abstiene cuando no tiene un dato conocido.

Lo puedo habilitar explícitamente con MODELO real y PERMITIR_RESPALDO. Si se activa, /salud muestra modelo_activo: respaldo y el generador debe registrarlo así.

No lo usé para reemplazar respuestas que fallaran por cuota o conexión durante una consulta real. En esos casos la app muestra el error del proveedor. Cuando la ruta real está disponible y pasa sus controles puedo ejecutar sin el respaldo; conservé la clase para probar ese modo por separado.

## Alcance de la prueba

Una prueba con las reglas simuladas no me dice cómo responde Gemini. En este cierre sí usé Gemini, pero sobre dos notas de ensayo. Eso todavía no comprueba todas las preguntas científicas, las consultas simultáneas ni los cálculos sobre tablas completas.

Guardé la descripción de la etapa anterior, cuando el cliente aún estaba incompleto y la carga era temporal, en [el histórico](historico/pre_cierre_respaldos.md).
