# Reanudación del ensayo y corrección de la salida

Fecha: 6 de diciembre de 2026. Trabajo local en la copia experimental.

## Resultado y decisión

Se corrigió una pérdida de texto al presentar la respuesta: cuando el modelo no enumeraba casos, la aplicación descartaba `aclaracion`. En el diagnóstico de hoy, ese campo contenía los tres valores de metalicidad y sus incertidumbres. La corrección conserva ese texto con las referencias válidas que devolvió el modelo. No completa ni inventa cifras y mantiene la abstención cuando falta la respuesta, la evidencia o una referencia válida.

La corrección está aplicada en la imagen `asistente-investigacion/api:aclaracion-ae04f335`, manteniendo `MODEL_RESPUESTA=gemini-3.6-flash` y `RAG_CONTEXTO_PARRAFOS=0`. El modelo activo no se cambió. La imagen anterior y el volumen están respaldados.

La ampliación de párrafos permanece desactivada: en una comparación controlada con `gemini-3.5-flash-lite` produjo una respuesta científicamente peor. No se adopta esa combinación por haber pasado pruebas de código o por utilizar menos texto.

## Disponibilidad del proveedor

Se repitió la consulta pendiente y su control desde la interfaz, usando primero la imagen anterior. Ambas completaron planificación, búsqueda y entrega del contexto a `gemini-3.6-flash`. Fallaron al generar la respuesta:

| Consulta | HTTP de la app | Código del proveedor | Duración |
|---|---:|---:|---:|
| VVV-CL001: discrepancias de metalicidad | 503 | 503 | 56,297 s |
| Tonantzintla 2: metalicidad, incertidumbre y técnica | 503 | 504 | 65,596 s |

Las trazas son `116e021f4eea4ffbb3ea0e9d719d396d` y `1f736b3736b54b6587039f9cc0fc6763`. Las dos tienen `entrada_modelo`, pero no `salida_modelo`. Los registros indican `cuota_diaria=False`; hoy no se observó el error de cuota diaria de ayer. Eso no demuestra disponibilidad estable ni permite diagnosticar una incidencia global de Google.

Google distingue los errores transitorios de servicio de los de cuota y recomienda reintentos limitados. Nuestra app ya tenía un máximo de tres intentos del SDK para determinados errores 5xx; no se añadió otra ronda de reintentos. [Guía oficial de resolución de problemas](https://aistudio.google.com/docs/troubleshooting).

## Generaciones aisladas con el contexto guardado

`gemini-3.5-flash-lite` había completado la planificación de las dos consultas. Se usó ese modelo en tres generaciones de diagnóstico, con un único intento por generación y un límite de tiempo de 30 segundos. No se cambió la configuración de la app ni se repitieron la búsqueda o los embeddings para estas llamadas.

| Entrada | Duración | Revisión del contenido |
|---|---:|---|
| Contexto original de VVV-CL001 | 2,278 s | Los tres resultados aparecen en `aclaracion`. La respuesta distingue discrepancia de explicación causal documentada. La cita seleccionada no cubre los tres resultados por sí sola. |
| Mismo caso con párrafos ampliados | 2,524 s | Omite el resultado propio de Haro Moya y atribuye la diferencia a instrumentos y muestras con demasiada certeza. El offset de 0,27 dex queda sin delimitar correctamente la comparación de estrellas en común. No se adopta. |
| Contexto original del control de Tonantzintla 2 | 2,038 s | Conserva −0,70, ±0,05 y ±0,03, APOGEE-2, Fe I y BACCHUS. Sigue sin explicitar «dex» y repite parte de la explicación. |

El offset de 0,27 dex está en el artículo: compara medidas de estrellas en común de MUSE con las determinaciones del propio trabajo cargado. No debe presentarse sin ese alcance al explicar las dos medias históricas. Además, documentar procedimientos diferentes no demuestra por sí solo una causa principal.

Estas fueron generaciones con entradas guardadas, no ejecuciones completas por HTTP con el modelo alternativo. La entrada de párrafos está identificada como reproducción local, con referencia a la traza real que la originó. Conservó 12 pasajes, pasando de 11.253 a 10.313 caracteres de texto sumado. Esa reducción no demuestra mejora científica.

Las tres salidas tuvieron estructura válida. Solo la primera comparación y el control se consideran útiles para continuar el diagnóstico; no se declara validado el modelo alternativo para todas las preguntas. La cobertura de citas y la atribución indirecta de estudios siguen requiriendo revisión.

## Corrección comprobada sin regenerar respuestas

Se conservaron las salidas originales del modelo. Se reprodujo su presentación con el código corregido, incluida una reproducción dentro de la imagen activa. Los valores antes ocultos en la aclaración aparecen ahora en el texto devuelto. No hubo una nueva generación para conseguir ese resultado.

Siete pruebas parciales cubren el contrato, aclaración y citas, entrada sin evidencia, referencia inexistente, respuesta vacía, duplicación y comportamiento de las listas de casos. El defecto provocado vuelve a descartar la aclaración: falló la prueba de contrato y `verificar_defectos.py` dio `DETECTADO` con código 0.

La suite completa dio **332 aprobadas, 3 omitidas y 14 advertencias**. `verificar_parciales.py` terminó con **5/5**: 11 componentes y 61 pruebas parciales. Las detecciones anteriores mantienen su evidencia histórica; el defecto de presentación se ejecutó hoy. La comprobación de referencias válidas no certifica que cada afirmación esté respaldada semánticamente por el fragmento citado.

## Actividad del curso y siguiente paso

Se mantuvo el criterio de las actividades: registrar el fallo, aislar la pieza, probar el contrato y conservar o descartar el ajuste según lo observado. La corrección de presentación se conserva; la ampliación de párrafos no se activa con los resultados actuales.

No se cambiaron los escenarios, la bitácora ni la zona automática del registro del cierre protegido del bloque 41. Sus cifras pertenecen al código que se ejecutó allí. No se copiaron las cifras del laboratorio a ese registro ni se declara una nueva ejecución completa aprobada.

Se preparó `compose.probar35.yaml` para una prueba temporal con el modelo alternativo y los párrafos desactivados. No se activó: cambiaría el modelo de respuesta elegido por el autor. Su decisión queda pendiente antes de probar ese recorrido completo. El cambio del modelo no sustituye la revisión científica.

El archivo `retoma_parrafos_actual.json`, en la carpeta principal del curso, identifica los respaldos, respuestas y trazas de esta vuelta. El respaldo incluye el volumen previo, los bundles del código y los archivos de Compose para volver a la imagen anterior. No contiene la clave secreta. No hubo push.
