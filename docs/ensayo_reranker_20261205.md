# Ensayo de reranker — 5 de diciembre

Se probó un reranker local sobre dos consultas del catálogo, antes de incorporarlo. El punto de retorno es `48df5b7`, respaldado en `_respaldo_pre_reranker_20261205_cd7f4ba6`. El servicio de la app y el cierre B41 se mantuvieron sin cambios durante el ensayo.

## Preguntas y expectativas

La primera pregunta es la consulta amplia sobre poblaciones múltiples que motivó el diagnóstico. Se reutilizó su traza `9c639083d412444ab355ef264f288fc2`. Sus tres referencias conocidas son la excepción de NGC 6717, su muestra de dos miembros y la mención de Ruprecht 106.

La segunda pregunta, sobre el artículo de 2022 de Tonantzintla 2, se ejecutó una vez en la app para guardar su selección actual. Su traza es `40bd2c002acd4015a1f3211c4d027bf6`. Se comprobaron el valor de metalicidad con su incertidumbre y el pasaje específico que explica el uso de líneas atómicas de Fe I. Este último es un pasaje de referencia, no la única redacción o descripción posible del método.

Las expectativas se fijaron en `experimentos/reranker/casos.json` antes de ejecutar el reranker. No se cambiaron para hacer pasar el modelo.

## Comparación final

Se usaron los mismos 60 candidatos por pregunta y el mismo número final de candidatos: 20 en la pregunta amplia y 5 en el control. El contexto se preparó con las mismas reglas de resúmenes, vecinos y focos. La selección capturada en la app y el método actual recalculado sobre el pool conservaron todos los criterios conocidos.

| Pregunta | Selección actual | Reranker local | Tiempo del reranker |
|---|---:|---:|---:|
| Casos y límites de poblaciones múltiples | 3/3 | 2/3 | 11,34 s |
| Dato y método de Tonantzintla 2 | 2/2 | 1/2 | 12,75 s |

Son recuentos de evidencia de referencia localizada, no porcentajes de respuestas correctas. En la pregunta amplia, el reranker dejó el pasaje de Ruprecht 106 en el puesto 27, fuera de los 20 seleccionados. En el control situó el pasaje de Fe I en el puesto 11, fuera de los 5 seleccionados. No fueron pérdidas provocadas por el ensamblado posterior.

Entre sus cinco primeros candidatos, el reranker local mejoró la cobertura de la pregunta amplia de uno a dos criterios, pero perdió el tercero incluso con veinte. En el control tampoco mejoró el resultado. Esa mejora parcial de orden no compensa la pérdida de cobertura final.

La comparación final evaluó 119 y 124 ventanas, sin recortar sus colas. El modelo tardó 2,49 s en cargar y el proceso alcanzó unos 520 MiB de memoria máxima. Se limitó a cuatro CPU y 2 GiB en Docker. Estos tiempos pertenecen al reranker aislado; no son la latencia total de la app ni una predicción para otro equipo.

## Comprobaciones previas y fallos conservados

La primera ejecución utilizó el tokenizador JSON del paquete. Su vocabulario tenía 30.522 identificadores frente a los 105.879 declarados por el modelo. La correspondencia tampoco coincidía con `vocab.txt`. Esa medición se conserva como un ensayo técnicamente inválido para juzgar la calidad del modelo.

Se corrigió la carga reconstruyendo el tokenizador BERT desde el vocabulario incluido, comprobando su tamaño y correspondencia. Una segunda ejecución seguía recortando muchos pasajes a 512 tokens. La ejecución final cubrió los pasajes completos con ventanas solapadas y usó la máxima puntuación por pasaje. No se tocaron los pesos, las preguntas ni los candidatos entre estas correcciones.

Los informes se conservan en [la primera medición](reranker_20261205/comparacion_multibert.json), [la carga validada con recorte](reranker_20261205/comparacion_tokenizador_validado.json) y [la medición por ventanas](reranker_20261205/comparacion_ventanas.json).

El [informe final controlado](reranker_20261205/comparacion_final.json) reutiliza las puntuaciones medidas y contrasta el control de producción directamente con la selección y entrada real guardadas en la traza. Así no se confunde el recorrido original con una reproducción. Los candidatos y las coberturas no cambiaron; este control no repitió la inferencia.

La [verificación del código final](reranker_20261205/comparacion_relleno_configurado.json) toma el símbolo de relleno desde el vocabulario del modelo. Se comprobó que los 120 candidatos reciben exactamente las mismas puntuaciones; la decisión no cambia. No se modificó el verificador de secretos.

## Decisión

**No integrar este modelo en la app.** Con esta política de selección no mejoró las dos comprobaciones y añadió tiempo de proceso. Esto no demuestra que cualquier reranker vaya a fallar: limita la conclusión a este modelo, sus entradas y estas dos preguntas. No se probaron aquí otros modelos ni se modificó el generador para compensar los resultados.

El prototipo queda separado y reproducible para evaluar otra opción sobre las mismas capturas, sin repetir indexación ni nuevas respuestas. Su [guía de ejecución](../experimentos/reranker/README.md) explica los archivos, el modelo verificado y el modo sin conexión.

Las [pruebas locales](reranker_20261205/pruebas_locales.md) dieron 268 aprobadas y 3 omitidas e incluyen el prototipo y el código existente. Se añadieron nueve controles del pool, las fuentes, el vocabulario, las ventanas, el foco literal y la conservación de la selección capturada. El exportador del texto activo se contrastó con la captura original: las versiones y los 704 fragmentos coinciden. El verificador de secretos dio 5/5.

Solo la preparación del caso de control hizo una consulta normal nueva al proveedor para obtener su traza. Las comparaciones del reranker se ejecutaron sin red y sin llamadas de generación ni embeddings. No se repitió una batería de preguntas científicas.

La aplicación conserva la selección anterior. No se añadieron dependencias, servicios, claves, puertos ni variables de reranking a su composición. El trabajo del bloque 41 sigue protegido en su carpeta y respaldo independientes. No se hizo push.
