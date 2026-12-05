# Consulta estructurada del catálogo

Estado: **prototipo disponible para prueba**, en una copia local sin remoto. La mejora está en `_mejora_estructura_rag_20261204`, rama `mejora-estructura`. El proyecto original, el laboratorio de 8091 y el cierre B41 se conservan.

Actualización del 5 de diciembre: el matiz pendiente entre correlación y anticorrelación se comprobó en [una repetición específica](precision_cientifica_20261205.md). La tabla de cinco preguntas de abajo conserva la revisión inicial.

## Qué se añadió

- Un lector de Markdown que conserva secciones, rutas de encabezados, tablas, columnas, filas y bibliografía. No consulta un modelo para preparar esa estructura.
- Estructuras persistentes ligadas al documento, catálogo, huella activa y versión del lector. Una actualización no usa la estructura de la versión anterior. Una estructura ausente o ilegible se declara no disponible.
- Operaciones de contar, listar, leer y comparar, seleccionadas por el planificador. Son familias de operaciones; no se añadieron respuestas preparadas por pregunta.
- Lectura de secciones completas para preguntas amplias y comparaciones. Si no puede reunir todas las fuentes de una comparación o excede el límite de contexto, lo informa sin presentar un recorte como completo.
- Selección por títulos internos de secciones y tablas, además de metadatos del documento.
- Lectura local de los esquemas de tablas. Conserva sus encabezados sin convertir notaciones de cantidades, como [Fe/H], en unidades inventadas.
- Ubicación y huella del documento en las evidencias estructuradas. Una evidencia derivada de un conteo se identifica como estructura local y no como un pasaje literal.

## El catálogo usado

Se importó una copia de los **4 documentos y 704 fragmentos** del laboratorio científico. Todos los fragmentos se compararon con los Markdown y coincidieron exactamente. La importación conservó los vectores y las huellas de la versión indexada; **no generó embeddings nuevos**. Se comprobó la igualdad de los fragmentos, sin afirmar que los bytes de los archivos fueran idénticos a los que produjeron la huella anterior.

La [migración](mejora_estructura/migracion_indice.json) registra el resultado. La copia de seguridad lógica anterior está en `_respaldo_pre_estructura_20261204/indice_cientifico_exportado.json`, fuera del repositorio.

| Archivo | Entradas bibliográficas | Autores declarados |
|---|---:|---:|
| Tonantzintla 2, 2022 | 108 | 13 |
| CAPOS, 2025 | 118 | 15 |
| VVV-CL001, 2026 | 87 | 14 |

Los conteos se contrastaron con la sección bibliográfica delimitada de cada Markdown. Corresponden a sus entradas, no a obras únicas ni a una auditoría independiente del PDF original. La tabla externa tiene nueve tablas Markdown y no se cuenta como artículo ni se le atribuye una bibliografía vacía de cero.

## Comprobación breve

Se usaron cinco preguntas distintas, con respuestas completas conservadas en [la primera comprobación](mejora_estructura/comprobacion_cinco.json). Solo se repitió la pregunta de columnas tras sus correcciones y se inspeccionó una vez su plan. No se ejecutaron las baterías científicas de veinte preguntas ni los escenarios del curso sobre este catálogo.

| Consulta | Resultado revisado |
|---|---|
| Cantidad de referencias por artículo, con errores de escritura | Satisfactoria: 108, 118 y 87, con las tres fuentes. |
| Cantidad de autores por artículo | Satisfactoria: 13, 15 y 14, con las tres fuentes. |
| Comparación breve de las conclusiones de ambos CAPOS | Parcial: usa ambas secciones, pero simplifica el matiz de la anticorrelación Mg-Al. |
| Columnas y unidades de Edad y metalicidad | Satisfactoria después del ajuste; devuelve los seis encabezados originales desde la estructura local. |
| Una sección inexistente de ensayos clínicos | Satisfactoria: informa la ausencia y no inventa citas. |

La [respuesta final de columnas](mejora_estructura/comprobacion_esquema_local.json), el [intento intermedio](mejora_estructura/comprobacion_tabla_corregida.json) y la [revisión de las cinco](mejora_estructura/revision_cinco.json) permiten distinguir el fallo inicial de lo corregido.

Las pruebas automáticas locales dieron **222 aprobadas, 3 omitidas y ninguna fallida**. Las omitidas son contratos de modo real que no reciben la clave en la batería aislada. Hay pruebas de bibliografía multilínea, apéndices separados, texto con código, bibliografía ambigua, persistencia, sustitución de versión, estructura corrupta, ausencia de sección, límites del listado y selección por título interno. Estas pruebas locales no consultan al proveedor.

## Cómo probar esta copia

- Interfaz: http://127.0.0.1:8093
- API y carga: http://127.0.0.1:8092/docs
- Catálogo: `cumulos-prototipo`, en un volumen propio de esta composición.

La app anterior sigue en 8091 y el cierre B41 sigue en 8080. Esta copia no reemplaza sus servicios ni vuelve válidas automáticamente sus mediciones para el código nuevo.

## Límites que siguen abiertos

La bibliografía requiere una sección identificable y entradas con viñetas o números. Una entrada puede continuar en varias líneas. Un formato ambiguo o declarado incompleto no se convierte en un total fiable. No se extrae ni transforma PDF.

Los títulos de sección y sus posiciones se conservan; las categorías como métodos o conclusiones son una ayuda de selección basada en encabezados reconocibles. No prueban que todo el método de un artículo esté concentrado en una sola sección.

Las listas declaran cuando muestran solo una parte. Las lecturas completas tienen un límite explícito de tamaño. Las tablas conservan sus valores, signos y unidades textuales; no se implementaron nuevas estadísticas sobre ellas.

La interpretación científica generada todavía necesita revisión: el matiz de la comparación inicial se atendió posteriormente en una repetición específica, documentada en la actualización del 5 de diciembre. No se presenta esta mejora como garantía de respuesta correcta a toda pregunta. No hay historial conversacional, gestión de usuarios ni selector visual de catálogos.

El siguiente paso es probar la app con tus preguntas y revisar los fallos que aparezcan por capacidad: selección de fuente, operación, evidencia o interpretación. Se conserva el resultado parcial en lugar de forzar una aprobación completa.

## Recuperación y revisión estándar — 5 de diciembre

La [iteración de recuperación diversa](diversidad_recuperacion_20261205.md) añade selección por apartados y una revisión local automática para nuevas cargas. El procedimiento se aplica al material de cada catálogo, sin respuestas escritas para estos papers. Las 239 pruebas locales pasan; el control mecánico del catálogo actual no encontró incidencias. La respuesta científica sobre poblaciones múltiples sigue siendo parcial y queda abierta para revisión.

Una [iteración posterior de cobertura](cobertura_recuperacion_20261205.md) añadió necesidades de evidencia, contexto del mismo objeto y presentación por caso. Las pruebas locales dieron 252 aprobadas y 3 omitidas. Recuperó los tres contenidos esperados con un plan fijado, pero la última petición normal de la interfaz siguió parcial. Ese límite queda abierto.
