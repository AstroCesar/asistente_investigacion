# Ensayo de contexto por párrafos completos

Fecha: 5 de diciembre de 2026. Trabajo local, separado del cierre del bloque 41.

## Resultado y decisión

El código y la imagen experimental están preparados, pero la opción permanece desactivada. Al repetir una sola vez la pregunta pendiente de VVV-CL001, el proveedor informó que se había agotado la cuota diaria: HTTP 503 en 4,461 segundos. No hubo una respuesta científica que revisar y no se hicieron más peticiones reales.

La comprobación con contextos guardados conserva los tres resultados de metalicidad, sus incertidumbres y los autores citados. También conserva los datos y la técnica del control de Tonantzintla 2. Esto comprueba disponibilidad de evidencia en el contexto; no demuestra cómo la redactará el modelo ni valida cada conclusión.

La aplicación activa sigue ejecutando el código anterior, con el mismo catálogo. La imagen nueva tiene una etiqueta propia y no lo reemplaza. El siguiente paso es cerrar la consulta pendiente con el proveedor disponible; después se puede comparar la opción nueva usando la consulta y su control.

## Qué se añadió

La búsqueda y sus rankings se mantienen. Antes de entregar el contexto, la opción intenta localizar la semilla recuperada en el cuerpo de su apartado y recuperar el párrafo literal que la contiene. Conserva fuente, versión, sección y los límites exactos del texto dentro de esa sección.

Se reutilizan las estructuras documentales que ya estaban guardadas. No se modificó la fragmentación, no se reconstruyó el índice y no se calcularon embeddings de documentos. La opción tampoco añade generaciones ni llamadas al proveedor.

Si no hay una ubicación inequívoca, la versión no coincide, el bloque contiene una tabla o el párrafo excede el límite, conserva el contexto anterior. No completa texto con suposiciones. Los párrafos repetidos de la misma fuente y versión se reúnen sin unir fuentes distintas.

El límite es de 6.000 caracteres por párrafo y 24.000 de texto de contexto. Si el contexto anterior ya supera el presupuesto total, la opción evita aumentarlo. Puede conservar pasajes anteriores más largos, por lo que estos límites no equivalen a un recorte absoluto de toda petición. Los límites están expresados en caracteres, no en tokens.

## Iteraciones del ensayo

| Paso | Observación | Decisión |
|---|---|---|
| Ampliar cada pasaje al párrafo de origen | Recuperaba texto completo, pero también podía ampliar pasajes de distancia y edad en una comparación de metalicidad | No conservar esa ampliación general en comparaciones |
| Exigir alcance de la propiedad comparada | Se amplían pasajes cuyo encabezado explicita la propiedad, o resultados cuantitativos ya reservados por el selector; el resto conserva el contexto anterior | Conservar este comportamiento como ensayo desactivado |
| Comprobar el recorrido con proveedor falso | La opción se integra en el catálogo sin alterar documentos ni añadir generaciones o embeddings de documentos | Pruebas de integración aprobadas; respuesta real todavía pendiente |

La regla de alcance es conservadora. Un encabezado genérico, una traducción o una referencia implícita pueden impedir una ampliación útil. Además, un párrafo puede tratar varias cantidades: el control local no equivale a una comprobación semántica de todas sus afirmaciones. No se añadieron nombres de cúmulos ni valores del catálogo a estas reglas.

## Comprobación con trazas guardadas

Se reconstruyó el contexto anterior antes de cambiarlo. Se conservan candidatos, selección, textos y estructuras de las mismas versiones activas. Cada párrafo nuevo se compara con el intervalo literal de su sección.

| Caso | Pasajes antes → después | Caracteres antes → después | Párrafos comprobados |
|---|---:|---:|---:|
| VVV-CL001 | 12 → 12 | 11.355 → 10.415 | 2 |
| Tonantzintla 2 | 6 → 6 | 15.556 → 14.504 | 3 |

Los caracteres son la suma del texto de los pasajes, sin separadores. La reducción no se usa como prueba de calidad científica.

Los criterios comprobados fueron:

- Se conservan −2,45 ± 0,24, −2,04 ± 0,02 y −2,25 ± 0,05 en el contexto de VVV-CL001.
- Los resultados históricos mantienen los autores y años citados por el archivo de Haro Moya; los originales de FT21 y OC22 no están cargados.
- No se amplía el apartado «4.5 Distance» ni se añade la explicación sobre la ley de extinción que había causado la confusión anterior.
- El control conserva −0,70, las incertidumbres ±0,05 y ±0,03 y la técnica BACCHUS.

Esta vuelta no contiene una nueva respuesta generada. La petición por cuota quedó registrada aparte de las trazas anteriores usadas para la reproducción.

## Relación con las actividades del curso

Se amplió el plan de pruebas parciales con el componente `expandir_contexto`: entrada, salida, doble, archivo de pruebas y defecto provocado. Tiene 16 pruebas aisladas, incluida una de contrato. Se introdujo en una copia mínima el defecto de devolver solo la semilla: ocho pruebas lo detectaron y el verificador terminó con código 0.

`python verificar_parciales.py` dio **5/5**: 10 componentes, 10 archivos con contrato y **54 pruebas parciales**. Las nueve detecciones originales conservan su evidencia histórica; el defecto nuevo se ejecutó en esta vuelta. Otras dos pruebas de integración comprobaron las opciones activada y desactivada con un índice temporal y un proveedor falso.

La suite completa dio **325 aprobadas y 3 omitidas**, con 14 advertencias de dependencias. La imagen se construyó y el código se comprobó en memoria con Python 3.11; el control de secretos dio **5/5**. No se escribieron archivos de caché en las carpetas del servicio durante esa comprobación.

La copia conservada del bloque 41 sigue sin cambios: código de ejecución `50dc619`, registro `7e7492b`, resultados previamente registrados de 14/14 escenarios, ejecución 5/5 y registro 6/6. Esas cifras pertenecen a esa versión. No se atribuyen al laboratorio actual ni se reescribió la zona automática del registro. La lectura externa de aquel nuevo registro continúa siendo un pendiente separado.

La validación de conclusiones con el modelo real sigue abierta. Tampoco se añadió memoria conversacional ni cálculo sobre tablas en esta vuelta.

## Repetir el ensayo y volver atrás

Desde la raíz de esta copia:

```powershell
$ensayo = Get-Content ..\parrafos_rag_actual.json -Raw | ConvertFrom-Json
python experimentos/comparaciones/ensayar_parrafos.py --entradas $ensayo.respaldo --salida "$($ensayo.respaldo)\parrafos_repetidos.json"
```

La opción es `RAG_CONTEXTO_PARRAFOS=1`; el ejemplo, Compose y la aplicación activa conservan `0`. El respaldo contiene un archivo de Compose para probar la imagen candidata y otro para regresar a la imagen anterior sin borrar el volumen. Activar la candidata y repetir las consultas reales queda pendiente hasta que se restablezca la cuota.

Se conservaron los bundles anterior y actual, las estructuras, trazas, resultados y una copia del volumen tomada con la API detenida. Se verifican por SHA-256. El archivo `parrafos_rag_actual.json`, en la carpeta principal del curso, identifica este respaldo y distingue el código experimental del código que ejecuta la app. No contiene la clave secreta.

No se hizo push. El proyecto original y el cierre del curso permanecen separados de este ensayo.
