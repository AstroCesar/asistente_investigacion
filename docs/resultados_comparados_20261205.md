# Conservar resultados completos al comparar estudios

Fecha: 5 de diciembre de 2026. Prueba local del laboratorio.

## Resultado y decisión

Se conserva el ajuste como mejora experimental de la selección. Los tres resultados de metalicidad que debían compararse llegaron completos al contexto enviado al modelo en una consulta real. La respuesta de esa consulta no se completó: hubo un tiempo de espera agotado al generar con `gemini-3.6-flash`. Por eso no se declara resuelta la respuesta final.

El control de Tonantzintla 2 respondió con su metalicidad, ambas incertidumbres y la técnica. Sigue sin explicitar la unidad «dex» en el texto de respuesta.

El siguiente paso es repetir únicamente la consulta de VVV-CL001 cuando el proveedor responda y revisar su atribución y explicación causal. En esta vuelta se hicieron dos peticiones desde la interfaz, sin repetirlas ni cambiar automáticamente de modelo.

## Qué faltaba y qué se cambió

El selector anterior reservaba pasajes sobre métodos y calibraciones, pero podía dejar fuera la introducción donde el artículo resume mediciones previas. Además, recortar una frase podía separar el valor de su incertidumbre o del estudio que lo publicó.

Ahora se reserva un pasaje con pares de valor e incertidumbre vinculados a la propiedad consultada. Puede proceder de la introducción. Ese pasaje conserva el bloque original y su continuación habitual, sin el recorte de foco utilizado para otros aspectos. La reserva comparte el cupo de tres prioridades con métodos y calibraciones; no aumenta el límite de pasajes por fuente.

La cercanía entre palabras y cifras no bastaba: en un mismo párrafo había distancia, velocidad y metalicidad. La asociación numérica se acota a la misma cláusula para que cifras de otras cantidades no aumenten la prioridad. El contexto conservado puede contener esas otras magnitudes; la instrucción de alcance sigue exigiendo que cada explicación corresponda a la propiedad preguntada.

La instrucción de respuesta pide conservar valores, incertidumbres, unidades y estudios. Si un documento resume otro trabajo que no está cargado, la respuesta debe aclarar esa procedencia indirecta.

No se añadieron nombres de cúmulos, valores de metalicidad ni respuestas preparadas al servicio. Tampoco se añadieron llamadas al modelo, dependencias o embeddings de documentos. Los filtros de objeto y propiedad de la vuelta anterior se mantienen.

## Comprobación con textos guardados

Se reconstruyó el contexto original de dos consultas antes de aplicar el selector nuevo. Se utilizaron las versiones activas de los mismos cuatro documentos y los mismos candidatos y rankings guardados.

| Resultado que debía conservarse | Procedencia en el catálogo |
|---|---|
| Fernández-Trincado et al. (2021): −2,45 ± 0,24 | Citado en la introducción del archivo de Haro Moya; el trabajo original no está cargado |
| Olivares Carvajal et al. (2022): −2,04 ± 0,02 | Citado en la misma introducción; el trabajo original no está cargado |
| Haro Moya et al. (2026): −2,25 ± 0,05 | Resultado del artículo cargado |

Los tres pares se conservaron. El pasaje reservado de la introducción mantuvo autores y años; su prioridad numérica contó los dos resultados de metalicidad, sin sumar las cifras cercanas de distancia y velocidad.

La reproducción de VVV-CL001 pasó de 12 a 11 pasajes y de 8.405 a 10.986 caracteres, al conservar más texto por pasaje. El control mantuvo exactamente sus seis textos. Esta comprobación no generó respuestas ni utilizó al proveedor.

El mecanismo reconoce pares de incertidumbre simétrica (`±`, `\pm` o `+/-`) y menciones textuales o siglas definidas. No interpreta cualquier notación matemática, no resuelve referencias implícitas y no sustituye una lectura científica del texto. Una cláusula con varias cantidades todavía puede requerir una asociación más precisa; los valores detectados se usan para seleccionar evidencia, no para calcular ni completar la respuesta.

## Dos peticiones reales desde la interfaz

| Consulta | HTTP | Duración | Resultado observado |
|---|---:|---:|---|
| ¿Por qué las metalicidades publicadas para VVV-CL001 no coinciden exactamente? | 503 | 67,312 s | Planificación y búsqueda completadas; los tres pares y la atribución histórica llegaron al modelo. La generación terminó con `ReadTimeout`. |
| Tonantzintla 2: metalicidad, incertidumbre y técnica | 200 | 9,984 s | −0,70, ±0,05 y ±0,03; Fe I, espectroscopía infrarroja de alta resolución, APOGEE-2 y BACCHUS. Falta explicitar «dex». |

La traza de VVV-CL001 es `3b887c26dea34ad3b9a8995f1ba01f15`. Conserva la etapa `entrada_modelo`, pero no `salida_modelo`: no hubo una respuesta científica que evaluar. Su contexto real tiene 12 pasajes. La cifra de 11 pasajes anterior corresponde a la reproducción con la planificación congelada.

El control quedó en `89788ea6c7db47b894c82a736994798e`. Las respuestas, errores y trazas completas se guardaron. Los dos tiempos son observaciones de estas peticiones, no promedios ni una medida de disponibilidad general.

## Pruebas, datos y regreso a la versión anterior

Pasaron **307 pruebas**, con **3 omitidas** y 14 advertencias de dependencias. Las ocho nuevas cubren notación numérica, atribución conservada, introducciones, prioridad de resultados, siglas, tablas parciales y separación de otras magnitudes cercanas. Estas pruebas comprueban el código; no certifican la corrección científica de las respuestas.

La comprobación de secretos dio **5/5**, incluida la imagen. Ambos servicios siguieron `healthy` y el archivo de Compose para volver atrás pasó su validación sin mostrar variables.

El catálogo conserva **4 documentos y 704 fragmentos**, con las mismas versiones y textos. Se comprobó que los 17 archivos del servicio en la imagen coinciden con el código probado. El proyecto original conserva sus 207 archivos comprobados y la copia del bloque 41 permanece sin cambios.

El respaldo identificado por `resultados_rag_actual.json`, en la carpeta principal del curso, contiene el código previo, la imagen anterior etiquetada, una copia del volumen tomada con la API detenida, trazas y resultados de ambas comprobaciones. El `LEEME.txt` explica cómo volver a la imagen anterior sin borrar el catálogo. No se copió la clave secreta.

Desactivar `RAG_COMPARACION_ASPECTOS` evita la reserva comparativa, pero no revierte la nueva instrucción de respuesta. Para recuperar el comportamiento completo anterior se utiliza la imagen conservada o el bundle en una carpeta nueva.

No se hizo push ni se sustituyeron las cifras del registro del curso por las de este laboratorio.
