# Línea de base de extremo a extremo (Bloque 40)

Registro histórico anterior a los ajustes. El resultado actual está en [la bitácora](bitacora_ajustes.md); el conjunto original de doce casos quedó guardado en [esta copia](evidencia_b40/escenarios_12.py.txt).

Fecha: 3 de diciembre de 2026. Los escenarios se escribieron antes de ejecutar la composición. Usan solamente `plan_transito.txt` y `registro_sesion.md`, dos archivos inventados para probar el servicio.

## Qué recorrí

Levanté `api` e `interfaz` con Docker Compose y esperé a que ambos aparecieran sanos. El ejecutor cargó los dos archivos por `POST /documentos` y envió las doce preguntas por `GET /preguntar` de la interfaz. Esa interfaz llamó a `POST /consultas` de la API. Repetí las preguntas directo contra la API para ubicar las fallas.

La API de esta etapa guarda el texto en memoria y responde con reglas temporales de `servicio/logica.py`. La carga devuelve `fragmentos_indexados: 0`: los archivos subidos todavía no entran a Chroma. El campo `modelo` de `/salud` indica si hay una clave configurada; **no demuestra** que esta ruta de consulta use Gemini. Este recorrido no hizo consultas al modelo.

## Resultado

`python ejecutar_escenarios.py --dos-veces`: **9 de 12** escenarios cumplidos, con los mismos resultados en la segunda corrida. Se compararon también los textos y las fuentes; el tiempo en milisegundos quedó fuera de esa comparación.

`python ejecutar_escenarios.py --destino api`: **9 de 12**. Fallaron E-05, E-06 y E-07 por ambos caminos. La interfaz, por lo tanto, no explica esas tres fallas.

| Caso | Qué esperaba | Qué ocurrió | Dónde mirar |
| --- | --- | --- | --- |
| E-05 | Que la pregunta sin tilde encontrara `10 minutos` y citara `plan_transito.txt` | La API se abstuvo y dejó las fuentes vacías | La comparación literal de preguntas en `servicio/logica.py` |
| E-06 | Que otra redacción encontrara el filtro `rojo` y citara `registro_sesion.md` | Se abstuvo sin fuentes | La misma comparación literal |
| E-07 | Que una pregunta sobre los dos datos incluyera ambos y citara los dos archivos | Se abstuvo sin fuentes | La lógica actual solo admite una de dos preguntas completas |

E-11, la pregunta vacía, devolvió **422** como indica el contrato de nuestra API; no corresponde cambiar su expectativa a 400 para imitar el ejemplo de la clase. Las preguntas fuera del material se abstuvieron sin citar archivos.

## Comprobaciones del ejecutor

Alteré solo en memoria la expectativa de E-01 de `10 minutos` a `11 minutos`: el ejecutor informó `falta '11 minutos' en respuesta` y el total bajó a 8 de 12. El archivo de escenarios quedó intacto.

Detuve la interfaz, ejecuté el script y los doce casos informaron `sin respuesta: ConnectError`; el script llegó al resumen sin abortar. Después volví a iniciar la interfaz y comprobé que ambos servicios estaban sanos.

## Qué falta para el catálogo propio

Los tres artículos y la tabla Markdown están preparados fuera del repositorio, pero **no se cargaron en esta prueba**. Antes de usarlos hay que unir la carga de archivos con un índice persistente, recuperar fragmentos de los archivos elegidos y comprobar que cada cita respalde la respuesta. La tabla real supera el tamaño del ejemplo pequeño definido en la guía: requiere una prueba aparte que conserve filas, columnas y unidades; partirla como texto no valida consultas numéricas. Si se usan servicios externos para embeddings o generación, primero hay que decidir qué material se puede enviar.

Esta línea de base conserva las tres fallas de redacción para medir si la próxima mejora realmente ayuda. No se ajustaron las expectativas para dejarlas en verde.
