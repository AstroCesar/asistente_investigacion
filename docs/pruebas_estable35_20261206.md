# Dos pruebas nuevas de la versión conservada

Fecha: 6 de diciembre de 2026. Se hicieron dos solicitudes por la interfaz, una por pregunta, sin repetirlas ni cambiar el código para ajustar sus respuestas.

## Versión comprobada

La API usó `asistente-investigacion/api:aclaracion-ae04f335`, imagen `sha256:29622f7d6a28e91b2fe8dae957cde12c5090d55bc2d8e45cd862be1514129c5a`, con el código conservado `9e7b8e1`. Tanto la preparación de búsquedas como la generación usaron `gemini-3.5-flash-lite`.

El modo fue real, sin respaldo simulado; se conservó la selección por aspectos y quedaron desactivados los ensayos de párrafos, respuesta por partes y citas por pasaje. Los hashes del servicio en ambas trazas coinciden con la captura anterior a las pruebas. No se reconstruyó la imagen ni se cambió `.env`.

## P-01: comparar dos artículos

Pregunta: «En los trabajos cargados de Tonantzintla 2 (2022) y VVV-CL001 (Haro Moya, 2026), ¿se obtuvo la metalicidad con la misma técnica? Compara sus resultados e incertidumbres y explica qué método usó cada uno.»

**Resultado: parcial.** HTTP 200, 6,225 segundos. La respuesta distinguió Fe I, APOGEE-2 y BACCHUS para Tonantzintla 2, frente al triplete de Ca II, FORS2/VLT y calibraciones de anchos equivalentes para VVV-CL001. Conservó −0.70 ± 0.05 (1σ) ± 0.03 (std/√N) para Tonantzintla 2 y citó ambos artículos.

Omitió −2.25 ± 0.05 dex para VVV-CL001, afirmando que no figuraba detalladamente en los pasajes. La traza muestra ese resultado en el fragmento 2, dentro del resumen del trabajo de Haro Moya. Por tanto, esta omisión observada pertenece a la generación, no a la ausencia del dato en el contexto recuperado. El modelo incluso citó ese fragmento.

Traza: `55cb2d1d24c04828b8f7fae3738a5803`. No se hizo otra consulta para intentar obtener una respuesta mejor.

## P-02: consultar una tabla sin completar datos ausentes

Pregunta: «En la tabla observaciones.md, ¿qué metalicidad y error figuran para Ton_2 y VVV-CL001? Si falta algún error, indícalo; usa solo esa tabla.»

**Resultado: cumple lo solicitado en este caso.** HTTP 200, 4,809 segundos. Devolvió Ton_2: −0.73, `err Met` 0.03; VVV-CL001: −2.45, con error no indicado. Usó exclusivamente `observaciones.md` y no completó la celda vacía con una incertidumbre tomada de los artículos.

La comprobación se hizo contra las filas originales del Markdown, líneas 245 y 378. El formato de respuesta contiene rótulos poco naturales, pero los datos solicitados y su fuente se conservaron.

Traza: `a314a43f7e064c2fbcf7cf2e1ab9a7c4`.

## Decisión y conservación

De las dos pruebas, una cumple y otra queda parcial. Dos HTTP 200 comprueban que ambas peticiones se atendieron; no convierten la omisión científica en un caso aprobado. Este resultado no permite afirmar que la versión responda bien cualquier pregunta amplia.

Se conserva la versión elegida como base para continuar. No se abrió otra ronda de cambios, ni se añadieron etapas de IA o se reindexaron documentos. La omisión de resultados disponibles en comparaciones amplias queda registrada como limitación conocida.

El catálogo mantiene textos y versiones idénticos: cuatro documentos y 704 fragmentos. Se comprobaron sin cambios los 207 archivos originales y la copia protegida del bloque 41. No se modificaron sus escenarios ni su registro de ejecución. No se repitió pytest: solo se realizaron estas dos pruebas reales y se añadió esta documentación.

Respaldo y resultados completos: `D:\Proyectos\Curso_Skillnest_IA\_prueba_estable35_20261206T224047Z`. Contiene el plan fijado previamente, ambas respuestas, las trazas, la revisión, la configuración elegida, el estado anterior y posterior del catálogo y el bundle local del repositorio. No incluye la clave. No hubo push.
