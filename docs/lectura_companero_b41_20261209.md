# Lectura de mi registro del Bloque 41

Le pedí a un colega de trabajo que leyera el registro sin una explicación mía y me dijera qué se había ejecutado, qué datos eran simulados y qué faltaba probar.

La fecha que indicó fue el 9 de diciembre de 2026, a las 15:00 HSP (UTC-03:00). Leyó registro_ejecucion.md de la versión c530004, correspondiente al código 51d8329. Esta revisión fue una lectura del documento; no le pedí que instalara Docker ni repitiera las pruebas.

## Constancia recibida

> Constancia de lectura
>
> - Documento: `registro_ejecucion.md` — Bloque 41, código `51d8329`
> - Lectura: 2026-12-09, 15:00 HSP (UTC-03:00)
>
> 1. Componentes ejecutados realmente: interfaz y API (contenedores de la imagen `asistente-investigacion/api:0.8-b41` + sha256), carga de TXT/Markdown a índice persistente, recuperación con Chroma (léxica + identificadores + embeddings), revisión de evidencia con Gemini y modo de consulta con Gemini sobre el catálogo persistente. Resultado reportado: 14/14 escenarios, 363 pruebas aprobadas / 0 fallas / 3 omitidas, verificador 5/5.
>
> 2. Datos simulados y respaldo: simulados únicamente `plan_transito.txt` y `registro_sesion.md` (notas de ensayo, no papers científicos). No se usó ningún componente de respaldo.
>
> 3. Sin probar: validación sobre los tres papers y la tabla (las 8 sondas de contexto fijo no la sustituyen); los tres contratos reales sin clave en la batería aislada (las 3 omitidas), aunque las consultas HTTP sí usaron el proveedor real; operaciones sobre columnas completas; atención simultánea de varios usuarios; el selector de modelos (otra copia, no participó); capacidad bajo carga (el espaciado de 20 s no la demuestra).
>
> 4. Confuso o contradictorio:
>
> - 7 iteraciones, 6 conservadas: no se explica el destino de la séptima.
> - "Las dos corridas 14/14" vs. el intento con pausa de 5 s que dio 13/14 y 14/14 (429 en E-05): no se aclara cuál corrida queda certificada.
> - Campo "Imágenes": etiqueta y digest sha256 marcados ambos "(healthy)", sin distinguir si son una o dos instancias.
> - Gemini como componente "real" frente a "3 omitidas por falta de clave": se aclara solo en prosa, la tabla de Componentes no lo distingue.
> - Alcance: `51d8329` cubre un subconjunto; el selector de modelos queda fuera.
> - "14/14 cumplidos" se lee como validación funcional y científica a la vez; solo sostiene lo primero.

## Qué aclaré después de la lectura

Conservé sus comentarios y corregí mis notas del [registro](registro_ejecucion.md):

| Lo que señaló | Qué aclaré | Dónde se puede comprobar |
|---|---|---|
| Siete ajustes y seis conservados | Descarté el ajuste 3 porque hacía responder sobre el filtro aunque se preguntara por la hora de A2. El ajuste 7 sí quedó. | [Bitácora](bitacora_ajustes.md). |
| Dos resultados diferentes | El cierre usa las dos corridas con veinte segundos de pausa: 14/14 y 14/14. Dejé aparte el intento con cinco segundos, que tuvo un 429 del proveedor. | [Resultado final](evidencia_b41/medicion_cierre.md) e [intento anterior](evidencia_b41/revision_evidencia_429_20261207.md). |
| No se distinguían las imágenes | La primera entrada es la API; el sha256 de la segunda identifica la interfaz. Son dos contenedores. Healthy era su estado durante la prueba. | Campo Imágenes y aclaración en el registro. |
| Gemini real y tres pruebas omitidas | Las corridas HTTP usaron Gemini. La batería aislada se ejecutó sin clave y omitió los tres contratos que la necesitan. | Sección Qué no se probó del registro. |
| El selector quedó fuera | Lo mantuve en otra copia. No formó parte de esta entrega. | Sección Qué no se probó del registro. |
| 14/14 podía parecer una validación científica | Aclaré que son catorce casos funcionales sobre dos notas simuladas. Me falta evaluar de forma completa el catálogo científico. | Escenarios y límites del registro. |

También expliqué el recuento de la bitácora: conservé seis ajustes, pero uno de ellos añadió casos y cambió el total de doce a catorce. El verificador cuenta como mejora solo los que mantienen el mismo conjunto; por eso informa cinco.

## Qué quedó de esta revisión

Mi colega pudo identificar los componentes reales, los datos simulados y los límites de la prueba. Sus observaciones me sirvieron para explicar mejor los resultados.

Después de aclarar mis notas comprobé que el registro siguiera cumpliendo sus seis condiciones. No cambié el código, el README, los escenarios, la bitácora ni la zona automática.

La constancia de arriba corresponde al texto que le envié originalmente. No tengo una segunda lectura suya de estas aclaraciones. Los resultados de las pruebas siguen siendo los de la ejecución del 7 de diciembre.
