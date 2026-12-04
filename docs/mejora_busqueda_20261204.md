# Revisión de la búsqueda del catálogo

4 de diciembre de 2026. Trabajo en la copia de laboratorio; el proyecto original se conserva.

## Qué cambió

La búsqueda combina ahora los resultados de embeddings con coincidencias de palabras e identificadores. Reconoce, por ejemplo, nombres escritos con espacios o guiones bajos. Para las comparaciones reserva contexto de cada documento solicitado, en vez de permitir que una sola fuente ocupe todos los pasajes.

Se corrigió un fallo confirmado: mencionar `observaciones` anulaba los artículos de 2022 y 2025. Ahora se reúnen los archivos y años mencionados con las fuentes válidas propuestas por el preparador. Una consulta exclusiva sigue limitada a sus fuentes, incluidas listas exclusivas de varios documentos. La palabra «solo» dentro de una comparación no se toma automáticamente como restricción de toda la consulta.

Las tablas se consideran bloques completos, dentro del límite de contexto existente. Para las consultas que enumeran objetos, el modelo selecciona las tablas mediante leyenda, encabezados y contexto de la muestra. Una tabla de cúmulos del bulbo no sustituye a la muestra de CAPOS. Esta selección añade una llamada breve al modelo en las consultas de listas; no recalcula embeddings del catálogo.

Se conserva el resumen de cada artículo seleccionado para distinguir los resultados propios de los antecedentes. La descripción del catálogo usa contenido de los artículos, además de sus títulos. También se precisaron las instrucciones sobre listas completas, métodos, unidades, atribuciones y sesgos de medida. Los artículos publicados ya no deben describirse como datos de práctica.

No se añadieron cálculos estadísticos ni respuestas científicas fijas. Los valores esperados del catálogo aparecen en los evaluadores, no en las reglas de respuesta de la aplicación.

## Resultados y cómo leerlos

La primera ronda dio **14 satisfactorias, cinco parciales y una fallida**. Las 20 devolvieron HTTP 200; la clasificación de contenido se hizo aparte.

Se guardaron dos rondas completas posteriores. Las mejoras no fueron uniformes: una perdió el pasaje de distancia de VVV-CL001; al restaurarlo se recuperó la respuesta. Otra confundió el catálogo general de cúmulos del bulbo con la muestra de CAPOS y volvió a perder fuentes en una lista exclusiva. Estos resultados se conservan; no se presentan como rondas aprobadas.

Después de corregir esos casos se repitieron los controles afectados. El estado por última comprobación es **18 satisfactorias y dos parciales** para las 20 preguntas originales. Es un consolidado de una ronda completa y controles posteriores: **no es una única corrida de las 20 preguntas sobre la última versión**.

| Control sobre la versión final | Resultado |
|---|---|
| Lista de los objetos de CAPOS, redacción original | Los 18 objetos, con su fuente |
| Lista de CAPOS con otra redacción | Los mismos 18 objetos |
| Catálogo general de la Tabla 6 del mismo paper | Su lista más amplia, sin confundirla con CAPOS |
| Tres valores de metalicidad de Ton 2 | Tres valores atribuidos a los tres archivos |
| Edad ausente, usando únicamente observaciones.md | Abstención, sin importar la edad desde otro paper |

El verificador inicial de las listas marcó `HP 1` como extra porque comparó literalmente ese nombre con `HP1`. Se corrigió la equivalencia de identificadores en el verificador y se añadió una revisión separada, conservando la respuesta y la marca inicial. No se repitió una llamada al modelo para corregir ese falso aviso.

Un agente preparó seis preguntas adicionales antes de ver las respuestas de los ajustes. Tras fijar la versión final se ejecutaron sin cambiar el código durante esa ronda. Su revisión contra las fuentes dio **cinco satisfactorias, una parcial y ninguna fallida**. No se ajustó el sistema para corregir esa pregunta parcial.

La suite local final pasó **193 pruebas**, con tres omisiones explícitas del modo real en el entorno unitario sin clave. Las pruebas nuevas cubren selección de fuentes, exclusividad, comparaciones mixtas, contexto repartido, tablas fuera de los primeros vecinos semánticos, conservación del resumen y selección del universo de una tabla.

## Qué falta

- **Q16, interpretación científica:** la respuesta sigue presentando diferencias de Fe/H entre poblaciones sin explicar suficientemente el sesgo de ASPCAP. La información y la cautela están en los archivos. Mejorar recuperación no garantiza por sí solo una interpretación fiel.
- **Q17, unidades y significado de columnas:** recupera los números, pero omite dex y llama error a `Delta_R`, cuyo significado no se desarrolla en el Markdown. Conviene completar la leyenda con una definición confirmada por el autor.
- **R04, precisión de una afirmación adicional:** la comparación es correcta, pero convierte un radio de selección de movimientos propios en una separación aproximada. Las afirmaciones adicionales también necesitan revisión de evidencia.
- **Formato de tablas:** el fragmentador existente puede fusionar dos tablas de idéntico encabezado separadas solo por líneas vacías. No se demostró que afecte a este corpus, que conserva leyendas y encabezados diferentes. Antes de prometer soporte general hay que preservar explícitamente las fronteras de tabla en futuras cargas.

Estas mediciones cubren este catálogo pequeño y preguntas concretas. No prueban exactitud universal ni eliminan la necesidad de revisar fuentes. Los cambios de recuperación e instrucciones se probaron juntos; no se aisló cuánto aporta cada uno.

## Evidencias conservadas

- Primera ronda: `evaluaciones/catalogo20_20261204T205915Z/`.
- Primera mejora y regresión de distancia: `evaluaciones/catalogo20_20261204T211429Z/`.
- Segunda mejora y confusión de muestras: `evaluaciones/catalogo20_20261204T212044Z/`.
- Control de comparación y exclusividad: `evaluaciones/controles_alcance_20261204T212511Z.json`.
- Controles finales de muestras y fuentes: `evaluaciones/controles_listas_20261204T212914Z/`.
- Preguntas independientes: `evaluaciones/reserva6_20261204.json`.
- Primera ejecución de esas preguntas: `evaluaciones/reserva6_20261204T212534Z/`.
- Ejecución sobre la versión final y revisión del agente: `evaluaciones/reserva6_20261204T213016Z/`.
- Diagnóstico de la cobertura anterior: `diagnostico_cobertura_20261204.jsonl`.

La revisión del agente es una comprobación auxiliar, no una revisión humana externa. Los criterios previos y las respuestas completas se guardaron separados de las valoraciones.

El respaldo anterior a los cambios está en `../_respaldo_pre_mejora_busqueda_20261204_ca706350`. El índice persistente se reutilizó; no se cargaron otra vez los archivos. No se hizo commit ni push. La app queda disponible en http://127.0.0.1:8091 con el catálogo cumulos-prototipo.
