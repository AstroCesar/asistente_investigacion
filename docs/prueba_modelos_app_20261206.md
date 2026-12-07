# Prueba temporal de 3.5 y nuevo intento de 3.6

Fecha: 6 de diciembre de 2026. Ensayo local autorizado por el autor.

## Resultado y decisión

Se dejó temporalmente `gemini-3.5-flash-lite` como modelo de respuesta porque completó las dos consultas por la interfaz. Se volvió a intentar `gemini-3.6-flash` con las mismas preguntas: ambas llegaron a generación, pero el proveedor devolvió errores 504 y 503.

La configuración de 3.6 se conserva para volver a probarla. Sus respuestas útiles anteriores no se descartan por estos fallos. Esta vuelta compara disponibilidad observada; no permite concluir que 3.5 sea científicamente superior.

En las cuatro peticiones se utilizó la misma imagen, `asistente-investigacion/api:aclaracion-ae04f335`, con la aclaración conservada y `RAG_CONTEXTO_PARRAFOS=0`. La preparación de preguntas siguió usando `gemini-3.5-flash-lite`. Solo se cambió, entre fases, el modelo de respuesta mediante archivos locales de Compose. No se modificó `.env` ni se añadió un cambio automático de modelo.

## Peticiones reales por la interfaz

| Modelo de respuesta | Caso | HTTP de la app | Código del proveedor si falló | Duración |
|---|---|---:|---:|---:|
| 3.5 Flash-Lite | VVV-CL001: discrepancias de metalicidad | 200 | — | 5,776 s |
| 3.5 Flash-Lite | Tonantzintla 2: metalicidad, incertidumbre y técnica | 200 | — | 4,939 s |
| 3.6 Flash | VVV-CL001: misma pregunta | 503 | 504 | 66,116 s |
| 3.6 Flash | Tonantzintla 2: mismo control | 503 | 503 | 20,840 s |

Las trazas de 3.5 son `426b6d9223cf4501ac17e591592dcb3b` y `26b3a77072744cdd8287299aa01cb6e3`. Las de 3.6 son `8ebe19a04ec34944861f6d96644acb33` y `070031e5199f40dfbfb07b85ccc69038`.

En 3.6, ambas trazas contienen `entrada_modelo` pero no `salida_modelo`. Los registros indican `cuota_diaria=False`. No se observó el aviso de cuota diaria de ayer y no se infiere una incidencia global de Google a partir de estas cuatro peticiones.

Los tiempos corresponden al recorrido completo de estas peticiones, sin incluir el arranque de contenedores. No son promedios ni una estimación de disponibilidad general. La app conserva los reintentos limitados que ya tenía el SDK.

## Revisión de las respuestas de 3.5

La respuesta de VVV-CL001 conserva una cautela correcta: los fragmentos documentan discrepancias y procedimientos distintos, pero no establecen una causa principal. Queda escueta: no presenta los tres valores con sus incertidumbres, aunque los tres pares estaban en el contexto. Esa omisión pertenece a la generación observada, no a la falta de esos datos en la búsqueda. La respuesta también repite parte de la explicación.

El control recupera −0,70, ±0,05 y ±0,03, y añade la dispersión 0,07 ± 0,02 dex. Describe APOGEE-2, BACCHUS y los parámetros fotométricos. La notación de la fórmula que acompaña al error de dispersión necesita más claridad; tampoco identifica expresamente el análisis de líneas de Fe I como en otras respuestas anteriores. Se conserva como un control útil, no como una validación completa del contenido científico.

No se corrigieron estas respuestas a mano ni se cambió el prompt para conseguir un resultado concreto.

## Qué se comparó y qué no

Se usaron las mismas preguntas, el mismo catálogo y el mismo código. El planificador se ejecutó de nuevo en cada petición. En el control, los textos entregados a ambos modelos fueron idénticos: 6 pasajes y 12.798 caracteres de texto sumado. En VVV-CL001 cambiaron ligeramente: 12 pasajes en ambos casos, con 11.253 caracteres para 3.5 y 11.558 para 3.6. Por tanto, esa pareja no constituye una comparación con contexto congelado.

Como 3.6 no produjo respuestas en esta vuelta, no hay una comparación científica de sus respuestas con las de 3.5. Que 3.5 haya respondido rápido no demuestra que resuelva mejor las preguntas amplias.

No se activaron los párrafos ampliados. La regresión registrada en la vuelta anterior sigue siendo motivo para no adoptar esa combinación con 3.5.

## Conservación y actividad del curso

El código del servicio no cambió durante esta comparación. Sus 18 archivos en la imagen coinciden con la revisión ya comprobada. No se repitió la suite de 332 pruebas ni la pauta de pruebas parciales por un cambio exclusivamente de configuración; se verificaron los recorridos reales, las trazas, los parámetros activos y los datos persistentes.

El catálogo conserva las mismas versiones y textos: 4 documentos y 704 fragmentos. El proyecto original conserva sus 207 archivos comprobados. La copia protegida del bloque 41 permanece sin cambios. No se reescribió su registro automático ni se reemplazaron sus cifras con las de este ensayo. No hubo push.

El respaldo indicado por `prueba_modelos_app_actual.json`, en la carpeta principal del curso, contiene la copia del volumen previa, los bundles del código, las respuestas completas, las cuatro trazas y los dos archivos de Compose. No contiene la clave secreta.

## Cómo continuar

La app de prueba queda en `http://127.0.0.1:8093` con 3.5 temporalmente. El siguiente intento de 3.6 puede reutilizar su archivo de Compose, sin reconstruir el catálogo ni cambiar los documentos. Ambos arranques y el regreso al modelo anterior están anotados en el `LEEME.txt` del respaldo.

Cuando 3.6 vuelva a generar una respuesta, se revisarán completitud, incertidumbres, atribución y límites de las conclusiones antes de decidir cuál conservar. No se programaron nuevos intentos ni una sustitución automática del modelo.
