# Modos de consulta y componente de respaldo

La API integra ahora la carga persistente de TXT/Markdown, la recuperación de Chroma y el cliente de Gemini. Se conservan las reglas de práctica para los modos simulado y de respaldo.

## Piezas de la ruta real

| Componente | Implementación | Qué demuestra una ejecución del ensayo |
|---|---|---|
| API e interfaz | Contenedores reales | Peticiones HTTP y comunicación por nombre de servicio. |
| Carga e índice | Archivos fragmentados, embeddings y Chroma persistente | Los pasajes se guardan en el catálogo activo. |
| Preparación y respuesta | Cliente real de Gemini | Interpreta y responde con los pasajes recuperados durante esa corrida. |
| Revisión de evidencia | Gemini comprueba cada parte antes de redactar; la aplicación valida las referencias | Distingue un dato respaldado, una respuesta parcial y la ausencia de respaldo en esa corrida. |
| Datos de ensayo | Dos notas simuladas | Permiten comprobar escenarios repetibles; no son resultados científicos. |
| Catálogo de papers | Archivos de ejemplo y evaluaciones aparte | No se carga automáticamente ni forma parte de los 14 escenarios del curso. |

## Respaldo que se conserva

| Pieza solicitada | Reemplazo | Contrato | Activación | Cómo se declara | Condición de retiro |
|---|---|---|---|---|---|
| Cliente real que no puede iniciarse | `ModeloRespaldo`, reglas de práctica | `responder(pregunta)` devuelve texto y fuentes; se abstiene sin dato conocido | `MODELO` real y permiso explícito mediante `PERMITIR_RESPALDO` | `/salud` muestra `modelo_activo: respaldo`; el registro toma ese modo | Puede dejar de usarse en la corrida cuando la ruta real está disponible y supera los controles correspondientes. La clase se conserva como opción de prueba identificada. |

La corrida de cierre se prepara con el modelo real y el respaldo desactivado. Su modo efectivo lo medirá el generador: este documento no adelanta el resultado.

El respaldo se decide al iniciar la consulta según la disponibilidad local del cliente. Una cuota agotada o un fallo del proveedor durante una consulta real devuelve un error visible; no se transforma silenciosamente en una respuesta de las reglas de práctica.

Una corrida simulada o de respaldo no demuestra cómo responde Gemini. Una corrida real con las notas de ensayo tampoco demuestra que se resolvieron todas las preguntas sobre los papers, que exista atención simultánea a varios usuarios o que toda interpretación científica sea correcta.

La descripción anterior de cliente incompleto y carga en memoria está preservada en `docs/historico/pre_cierre_respaldos.md` como evidencia de la etapa previa.
