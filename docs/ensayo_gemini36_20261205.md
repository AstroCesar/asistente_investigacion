# Gemini 3.6: prueba de redacción con contexto fijo

Fecha: 5 de diciembre de 2026. Ensayo local de dos preguntas, no una evaluación general del RAG.

## Resultado y decisión

Gemini 3.6 Flash devolvió las dos respuestas sin errores del proveedor y con citas válidas dentro del contexto recibido. Tardó 13,5 y 10,5 segundos. En estas dos respuestas presentó con mayor claridad el alcance de un caso de comparación y la técnica empleada para medir una metalicidad.

Se habilitó **solo para redactar en la app local**, como prueba del prototipo. La preparación de la búsqueda y la selección de tablas siguen utilizando Gemini 3.5 Flash-Lite. La opción puede revertirse sin reconstruir el índice.

Dos respuestas no prueban estabilidad general ni garantizan preguntas nuevas. Tampoco se ha validado todavía una consulta completa con 3.6 desde la interfaz: el ensayo utilizó entradas exactas de consultas guardadas. La API y la interfaz están sanas y la configuración activa se comprobó dentro del contenedor.

## Comparación realizada

Se hicieron cuatro llamadas: las mismas dos preguntas por dos modelos. No hubo repeticiones adicionales. No se volvió a ejecutar la planificación, recuperación, selección de pasajes ni embeddings para esta comparación.

| Pregunta | Flash-Lite actual | Flash 3.6 |
|---|---|---|
| Casos con evidencia débil o sin detección de poblaciones múltiples | Respuesta en 2,7 s | Respuesta en 13,5 s |
| Metalicidad, incertidumbre y técnica de Tonantzintla 2 | Respuesta en 2,4 s | Respuesta en 10,5 s |

Los contextos tenían 23 y 5 pasajes. Las huellas de la pregunta, instrucciones, contexto y parámetros solicitados coinciden para ambos modelos en cada caso. Se mantuvo el mismo esquema JSON y se solicitó temperatura 0. Esto no obliga a ambos modelos a tener la misma política de generación: Google indica que 3.6 ignora ese parámetro, y cada modelo conserva su razonamiento predeterminado. [Configuración del proveedor](https://aistudio.google.com/docs/troubleshooting#check-api)

## Revisión de las respuestas

En la pregunta sobre poblaciones múltiples, ambos modelos mencionaron NGC 6717 y Ruprecht 106. Flash-Lite dejó impreciso el alcance externo de Ruprecht 106 y añadió cautelas metodológicas generales. La respuesta presentada por la app con 3.6 distinguió expresamente el caso citado de la literatura, conservó su carácter tentativo y trató los dos miembros de NGC 6717 como una limitación observacional. También distinguió no detección de inexistencia física.

El JSON bruto de 3.6 todavía utilizó «debido a» al resumir la muestra pequeña. Ese resumen se conserva en el informe completo; la app presenta los campos de cada caso y su aclaración, que expresan la limitación de la evidencia. No se da por correcto todo el texto bruto ni se oculta ese matiz.

En el control de Tonantzintla 2, 3.6 respondió [Fe/H] = −0,70 ± 0,05 dex, conservó la incertidumbre adicional reportada y señaló espectroscopia de alta resolución en el infrarrojo cercano, líneas de Fe I y BACCHUS. Las citas corresponden al artículo de 2022. Flash-Lite también obtuvo el dato y la técnica, con una presentación más cargada de notación.

La revisión comprueba estas dos respuestas contra sus pasajes. No son respuestas añadidas al programa ni reglas sobre estos cúmulos: el servicio sigue recibiendo los documentos y la pregunta de cada catálogo.

## Consumo y límites

El proveedor informó 15.636 y 8.116 tokens de entrada por modelo. Flash 3.6 utilizó 2.541 y 1.556 tokens de salida más razonamiento; Flash-Lite, 494 y 264. No se informaron tokens de caché en estas cuatro llamadas.

Con las tarifas pagadas publicadas para el 5 de diciembre, las dos llamadas de 3.6 se estiman en USD 0,033178 y las dos de Flash-Lite en USD 0,009021. Es una estimación a partir del uso informado, no una factura ni una proyección mensual. El acceso de la cuenta puede corresponder a otra modalidad. [Ficha y precios de 3.6](https://aistudio.google.com/docs/models/gemini-3.6-flash#pricing)

La comparación admite 60 segundos y un intento por petición. La app conserva 20 segundos por intento al proveedor y la interfaz mantiene su espera de 90 segundos. Las dos respuestas de 3.6 quedaron por debajo de los 20 segundos en este ensayo; preguntas más difíciles pueden superar ese plazo.

## Configuración y regreso

En el `.env` local se cambió únicamente:

```dotenv
MODEL_RESPUESTA=gemini-3.6-flash
```

`MODEL_NAME` conserva `gemini-3.5-flash-lite`. No cambió el modelo de embeddings, el código del servicio, la imagen ni el volumen. La API fue recreada con esa configuración y se comprobó la elección efectiva dentro del contenedor. El ejemplo de configuración mantiene la opción vacía para conservar el comportamiento anterior al crear una copia nueva.

Para volver al modelo anterior, deja `MODEL_RESPUESTA=` vacío y ejecuta desde la raíz de esta copia:

```powershell
Remove-Item Env:MODEL_RESPUESTA -ErrorAction SilentlyContinue
docker compose up -d --no-build --no-deps --wait api
```

El archivo `gemini36_actual.json`, en la carpeta principal del curso, identifica el respaldo. Allí se conservan el código previo, las dos trazas, las cuatro respuestas completas, los errores si los hubiera, consumo, huellas y valor anterior de la opción de redacción. No se copia la clave secreta. El respaldo completo del volumen anterior sigue identificado en ese registro.

La exportación del catálogo coincide con la conservada antes de los ensayos: 4 documentos, 704 fragmentos y las mismas versiones y texto. No se cargaron archivos ni se regeneraron embeddings. La copia conservada del bloque 41 y el proyecto original permanecen separados. No hubo push.

Las 277 pruebas locales aprobadas y 3 omitidas corresponden al código modular previo, que no se modificó en este ensayo. No se repitió esa suite por un cambio de documentación y de una opción local; las cuatro llamadas reales y las comprobaciones de la app se registran aparte.
