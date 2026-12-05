# Selección de evidencia para comparar mediciones

Fecha: 5 de diciembre de 2026. Cambio local del laboratorio, separado de la versión conservada del bloque 41.

## Resultado de esta vuelta

Se conservó el ajuste. La pregunta sobre limitaciones al comparar metalicidades ahora recibe pasajes de calibraciones y los utiliza en su respuesta. El control de Tonantzintla 2 mantiene su valor, incertidumbre y técnica. Ambas consultas reales devolvieron HTTP 200; no se repitieron después.

La mejora comprobada es de cobertura de evidencia en esta comparación. No demuestra que todas las comparaciones científicas estén resueltas ni que los errores temporales del proveedor hayan desaparecido.

## El problema que se observó

El primer intento del usuario terminó con un 504 del proveedor. El segundo respondió en 43,7 segundos, pero mezcló limitaciones de edad y distancia con las de metalicidad y agregó errores de K y Ca sin justificar su relación con [Fe/H]. Tampoco explicó las calibraciones del triplete de calcio.

La traza `d4ef7baf9de94367b3ff1fef10831846` mostró que los pasajes sobre esas calibraciones estaban entre los candidatos, incluso en posiciones altas de algunos rankings semánticos. Quedaron fuera de la selección enviada al modelo. La preferencia por frases generales de limitaciones y la mezcla con el ranking de palabras podían desplazarlos.

## Qué cambió

El nuevo módulo `servicio/comparacion.py` reserva, dentro del cupo de cada fuente, evidencia sobre procedimientos, calibraciones o escalas, incertidumbres y muestra. La reserva ocupa como máximo tres sitios y deja al menos dos al ranking general. No aumenta el número de pasajes permitido.

La propiedad se obtiene de los términos informativos compartidos por las reformulaciones de la pregunta. No hay nombres de papers, cúmulos ni valores científicos en el selector. Se exige que el aspecto esté relacionado con esa propiedad en la frase. Para incertidumbres se comprueba además la relación expresada: que una propiedad contribuya al error de otra no convierte ese error en uno propio.

Se evita priorizar índices de secciones, introducciones y bibliografías como si describieran el procedimiento aplicado. Entre pasajes comparables se conserva el ranking semántico, sin volver a sumar el peso de las palabras generales. Los focos enviados son texto literal; las citas siguen adjuntando el pasaje original.

La ruta anterior se conserva para consultas sencillas, enumeraciones de no detecciones o casos sin un tema compartido reconocible. El selector combina reglas y rankings; no comprende cualquier sinónimo o relación causal y puede fallar. La presencia de los pasajes tampoco garantiza que el modelo los interprete correctamente.

En esta vuelta no se cambió el planificador, el modelo, las instrucciones de generación ni el índice. Así se pudo revisar el efecto de la selección antes de agregar otra modificación.

## Comprobación sin proveedor

Se conservaron las trazas y todas las ventanas de las versiones activas. Primero se reprodujeron exactamente los textos enviados en las consultas originales. Sobre esos mismos candidatos, consultas y rankings se comparó la selección anterior y la nueva.

| Control | Antes | Después |
|---|---:|---:|
| Pasajes de la comparación, incluidos resúmenes | 23 | 23 |
| Caracteres de texto enviados | 35.818 | 28.814 |
| Pasajes que explicitan las tres calibraciones | 0 | 1 |
| Contexto del control de Tonantzintla 2 | 6 pasajes | Los mismos 6 textos |

El texto se redujo aproximadamente un 20 %. Los primeros ensayos locales recuperaban una calibración, pero todavía priorizaban un índice de secciones o la contribución de la metalicidad al error de edad. Esos intentos permanecen en el respaldo. Solo se activó la variante que recuperó las tres calibraciones y mantuvo idéntico el control.

Esta comprobación no hizo llamadas al proveedor ni generó embeddings. El ejecutor está en `experimentos/comparaciones/ensayar_seleccion.py`. Sus expectativas científicas se comprobaron contra los papers del ensayo, no se incorporaron como respuestas al servicio.

## Dos consultas reales desde la interfaz

| Caso | Estado | Tiempo | Resultado revisado |
|---|---:|---:|---|
| Limitaciones para comparar metalicidades | 200 | 37,1 s | Menciona V15, V18 y DP20, el efecto del procedimiento ASPCAP y el alcance de las escalas citadas. Ya no usa los errores de K y Ca como si fueran errores de [Fe/H]. |
| Tonantzintla 2: dato, incertidumbre y técnica | 200 | 9,9 s | Conserva −0,70 ± 0,05 dex y la incertidumbre adicional reportada; identifica líneas de Fe I, BACCHUS y espectros APOGEE-2 de alta resolución. |

La consulta real de comparación quedó en `09f6429241b0418a9e2837bca8333549`; la de control, en `747980f18ba041fe81c2b26cfa7eef8e`. Ambas usaron Gemini 3.6 para redactar y Flash-Lite para preparar la búsqueda. La comparación nueva envió 23 pasajes y 25.553 caracteres de texto; el planificador reformuló ligeramente las búsquedas. Por eso esa corrida real se distingue del ensayo controlado con el plan congelado.

La afirmación sobre las escalas está respaldada por el artículo de Geisler: indica que comparar las diversas escalas queda fuera de su alcance y presupone un acuerdo razonable entre ellas. El corrimiento de temperaturas y [Fe/H] de 2P también aparece expresamente en el paper. El desplazamiento de EW de Haro Moya se vincula a unos 0,03 dex; el dato de las siete estrellas de Tonantzintla 2 y su enrojecimiento variable están documentados.

Queda un matiz de presentación: la respuesta todavía reúne el contexto de alta extinción con las limitaciones de medición. No cuantifica que esa extinción produzca por sí sola un error concreto en [Fe/H], y no debe leerse así. También puede explicar mejor el contraste entre BACCHUS/Fe I y CaT en lugar de limitarse a resumir cada artículo. La mejora cubre el hueco principal; no convierte la respuesta en una revisión exhaustiva.

Los tiempos corresponden a una corrida por caso. No son promedios ni prueban una reducción estable de latencia. Los 504 anteriores siguen registrados como fallos reales. La disponibilidad del proveedor se revisa por separado.

## Verificación técnica y regreso

Pasaron **289 pruebas locales**, con **3 omitidas**. Doce pruebas nuevas usan ejemplos de conductividad para comprobar la selección, el alcance de los errores, la diversidad de calibraciones, los cupos, los focos literales y la opción de regreso. No prueban todas las interpretaciones científicas. El control de secretos dio **5/5**, incluida la imagen construida.

La composición local tiene `RAG_COMPARACION_ASPECTOS=1`. El ejemplo conserva `0`, que utiliza la selección anterior. Para desactivar este ajuste sin cambiar el modelo ni los documentos:

```dotenv
RAG_COMPARACION_ASPECTOS=0
```

Luego, desde la raíz de esta copia:

```powershell
Remove-Item Env:RAG_COMPARACION_ASPECTOS -ErrorAction SilentlyContinue
docker compose up -d --no-build --no-deps --wait api
```

El archivo `comparacion_evidencias_actual.json`, en la carpeta principal del curso, identifica el respaldo. Incluye bundle previo, imagen anterior etiquetada, configuración de recuperación, copia del volumen tomada con la API detenida, trazas originales y posteriores, ensayos sin proveedor y respuestas completas. La opción anterior se guarda aparte, sin copiar la clave.

El catálogo conserva sus 4 documentos y 704 fragmentos. No se regeneraron embeddings de documentos; las consultas reales utilizaron sus embeddings de búsqueda habituales. El proyecto original y la copia conservada del bloque 41 permanecen intactos. No hubo push ni se trasladaron métricas al registro del curso.
