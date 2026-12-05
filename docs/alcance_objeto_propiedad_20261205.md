# Separar el objeto de la propiedad preguntada

Fecha: 5 de diciembre de 2026. Ajuste local del laboratorio, sin publicación.

## Evaluación y decisión

Se conserva el ajuste porque corrigió el error causal observado: la respuesta nueva ya no atribuye las diferencias de metalicidad de VVV-CL001 a una explicación que el paper daba para la distancia. Dice expresamente que los fragmentos no establecen una causa principal y compara los procedimientos documentados.

La cobertura bibliográfica sigue parcial: no recuperó el valor de Olivares Carvajal et al. (2022), −2,04 ± 0,02, ni la incertidumbre de la estimación de Fernández-Trincado et al. (2021), −2,45 ± 0,24. Esos datos existen en el documento, pero no llegaron al nuevo contexto. No se declara resuelta toda la pregunta ni se atribuye esta omisión al modelo sin revisar la selección.

El siguiente ajuste recomendado es conservar en el contexto las mediciones de cada estudio y sus incertidumbres antes de redactar una explicación. Esta vuelta se limita al alcance de la evidencia y la prudencia causal.

## Qué fallaba

La consulta original quedó en la traza `46cf3a74ead34e039fa1e7768c58a595`. Su respuesta trasladó a [Fe/H] una explicación de la sección «4.5 Distance»: diferencias de metodología y de ley de extinción aplicadas a estimaciones de distancia.

El selector también utilizaba partes del identificador del cúmulo como tema. Según la fuente, sus anclas incluían «VVV», «CL» y «001». Encontrar ese objeto no bastaba para que un pasaje sobre otra propiedad pudiera justificar la respuesta.

## Qué se cambió

1. Se conservó `tema`, un campo que ya devolvía el planificador pero se perdía al normalizar las consultas de contenido. Ahora identifica en inglés la propiedad o fenómeno central, separado de los nombres e identificadores. Se usa la misma llamada de planificación.
2. Los identificadores alfanuméricos se separan de los términos temáticos. Se admiten variantes con guiones, espacios y distinta caja; esta extracción no cubre cualquier nombre o error de escritura.
3. En las comparaciones, el objeto delimita el estudio o pasaje y la propiedad delimita qué evidencia puede apoyar la respuesta. El objeto puede heredarse del título de su estudio; se conservan las siglas que el documento haya definido. El filtro se aplica también a los resúmenes añadidos al contexto.
4. La instrucción de respuesta exige que las causas y sus citas correspondan a la propiedad preguntada. Métodos o muestras diferentes no se presentan automáticamente como una causa principal demostrada. Si no hay respaldo causal pertinente, se comparan los hechos documentados y se expresa ese límite.

No hay nombres de cúmulos, valores de metalicidad ni respuestas de esta pregunta en las reglas del servicio. Las pruebas nuevas usan un sensor y mediciones de conductividad para comprobar el mecanismo con otro vocabulario.

La selección sigue dependiendo de términos, metadatos, siglas y una planificación del modelo. Puede perder pasajes con vocabulario implícito o relaciones no reconocidas. Es una mejora comprobada en este caso, no una validación semántica universal de cada afirmación.

## Comprobación sin llamadas al proveedor

Se guardaron el contexto original, candidatos, rankings y versiones de los documentos. Se reconstruyeron los textos que recibió el modelo. El ranking anterior se tomó de la traza real; no se sustituyó por una reproducción del código nuevo.

| Comprobación | Resultado |
|---|---|
| Explicación de distancia usada como causa de metalicidad | Presente antes; fuera del contexto nuevo |
| Tema inferido a partir de las reformulaciones guardadas | «metallicity», sin partes del identificador |
| Contexto de la consulta de VVV-CL001 | 23 → 11 pasajes; 35.214 → 9.197 caracteres |
| Control de Tonantzintla 2 | Los mismos 6 textos en la reproducción controlada |
| Comparación abierta de la vuelta anterior | Conserva pasajes sobre calibraciones |

Estas comprobaciones no generaron respuestas ni embeddings. Se conservaron las salidas intermedias y la variante validada en el respaldo.

## Dos consultas reales desde la interfaz

| Caso | HTTP | Tiempo | Revisión |
|---|---:|---:|---|
| Por qué no coinciden las metalicidades publicadas de VVV-CL001 | 200 | 15,5 s | Ya no usa la ley de extinción como causa principal; compara calibraciones y el offset de EW. Faltan parte de los valores y sus incertidumbres. |
| Tonantzintla 2: metalicidad, incertidumbre y técnica | 200 | 10,4 s | Conserva −0,70, ±0,05, la incertidumbre adicional reportada, Fe I, BACCHUS y APOGEE-2. Faltó explicitar «dex» en la respuesta. |

La traza nueva de VVV-CL001 es `b016d7d28efa404da80b0e6ca2eeb43b`; la del control, `146f3b35f6144bceb414baff845b7ccb`. Ambas conservaron `tema: metallicity`. La búsqueda real reformuló las subconsultas: el contexto nuevo de VVV-CL001 tuvo 12 pasajes y 8.405 caracteres. Los números de la corrida real se distinguen de los del ensayo congelado.

No se repitieron estas dos llamadas desde la interfaz. Los tiempos no son promedios ni garantizan disponibilidad. Los errores 504 anteriores permanecen registrados.

## Pruebas y respaldo

Pasaron **299 pruebas locales**, con **3 omitidas**. Las diez nuevas comprueban el identificador compuesto, la propiedad declarada, el alcance del error, la herencia desde el título, la ruta de apartados, siglas y variantes del identificador, así como la conservación de `tema` sin una llamada adicional. El control de secretos dio **5/5**, incluida la imagen.

El catálogo conserva 4 documentos y 704 fragmentos. No se regeneraron embeddings de documentos. El proyecto original y la copia conservada del bloque 41 permanecen separados y sin cambios.

El archivo `alcance_rag_actual.json`, en la carpeta principal del curso, identifica el respaldo: código anterior, imagen anterior etiquetada, trazas completas, respuestas nuevas, ensayos sin proveedor y volumen copiado con la API detenida. El `LEEME.txt` contiene el comando para volver a la imagen anterior conservando el volumen. No se incluye la clave secreta.

`RAG_COMPARACION_ASPECTOS=0` desactiva el filtrado comparativo, pero no revierte los cambios del planificador ni de la instrucción de generación. Para regresar al comportamiento completo de antes de esta vuelta se utiliza la imagen anterior o se recupera el bundle en una carpeta nueva. No hubo push ni se actualizaron las cifras del registro del curso con las del laboratorio.
