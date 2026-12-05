# Modelo de respuesta separado y primera comparación

Fecha: 5 de diciembre de 2026. Trabajo local, sin publicación.

Este informe conserva el ensayo de Gemini 3.8. Después se realizó [una comparación con Gemini 3.6](ensayo_gemini36_20261205.md), habilitado únicamente como prueba de redacción local. Las cifras de este primer ensayo no cambian.

## Decisión

Se conserva Gemini 3.5 Flash-Lite en la app. Gemini 3.8 Flash queda como candidato experimental, sin activar: respondió una vez y falló tres veces entre las cuatro llamadas realizadas. La única respuesta que entregó tardó 50,5 segundos. No hay una comparación completa y estable que justifique reemplazar el modelo actual.

La separación sí queda instalada y comprobada. `MODEL_RESPUESTA` permite elegir el modelo que redacta sin cambiar el que interpreta la pregunta ni el que selecciona tablas. Vacío conserva el comportamiento anterior. Los embeddings y el índice siguen iguales.

## Qué se comparó

Se utilizaron dos entradas exactas de trazas reales, con 23 y 5 pasajes respectivamente. No se repitieron búsqueda, selección, compresión de pasajes ni embeddings. Ambos modelos recibieron las mismas instrucciones, pregunta, contexto, temperatura 0 y contrato JSON. Cada caso conserva una misma huella de entrada en todas sus llamadas.

Primero se hicieron cuatro llamadas: dos preguntas por dos modelos. Después se repitió cada pareja una sola vez porque el candidato había fallado. El límite quedó en ocho llamadas de generación. Las consultas de disponibilidad solo leyeron las fichas de los modelos.

| Pregunta | Modelo | Primer intento | Segundo intento |
|---|---|---|---|
| Casos y límites sobre poblaciones múltiples | 3.5 Flash-Lite | Respuesta en 5,3 s | Respuesta en 5,0 s |
| Casos y límites sobre poblaciones múltiples | 3.8 Flash | Error 503 en 2,8 s | Respuesta en 50,5 s |
| Metalicidad, incertidumbre y técnica de Tonantzintla 2 | 3.5 Flash-Lite | Respuesta en 2,9 s | Respuesta en 4,1 s |
| Metalicidad, incertidumbre y técnica de Tonantzintla 2 | 3.8 Flash | Error 504 en 58,6 s | Error 504 en 58,6 s |

Son ocho observaciones, no una tasa de fiabilidad general de los modelos. Los errores 503 y 504 ocurrieron en la llamada al proveedor; no fueron errores de interpretación científica ni fallos de validación del JSON. Las fichas estaban disponibles, pero eso no garantizó que las peticiones de generación terminaran.

## Qué mostró el contenido

En su única respuesta disponible, 3.8 Flash incluyó NGC 6717 y Ruprecht 106. En la salida que presenta la app distinguió la muestra principal de CAPOS del caso de comparación citado, mantuvo el carácter tentativo de Ruprecht 106 y explicó que los dos miembros de NGC 6717 limitan la inferencia. No confundió esa limitación con una prueba física de ausencia.

Hay un matiz que conservar: su texto de resumen previo al renderizado utilizó «debido a» al hablar de las dos estrellas. La app presenta los campos de cada caso y la aclaración, donde se expresa como limitación observacional. Por eso se conservaron tanto el JSON original como la respuesta presentada; no se da por correcto todo el texto bruto del modelo.

El modelo actual también incluyó ambos objetos en estas repeticiones, pero dejó formulaciones imprecisas: en un intento aplicó una cautela general sobre ASPCAP al caso concreto de NGC 6717, y en otro no dejó tan claro el carácter externo de Ruprecht 106. El control de metalicidad sí mantuvo el dato y la técnica con citas del paper de 2022. Esto no borra las respuestas parciales observadas antes ni demuestra que el modelo actual resuelva todas las preguntas.

No hay salida de 3.8 para el control de metalicidad que permita comparar su calidad en ese caso. Tampoco se midió un nivel de razonamiento distinto al predeterminado, ni se probaron otros modelos o un chat completo con 3.8.

## Tiempo y costo

La prueba permite 60 segundos por llamada y un solo intento automático. La app conserva su cliente con 20 segundos por intento; no se ampliaron sus plazos para acomodar al candidato. La interfaz mantiene su espera previa de 90 segundos. Un resultado de 50,5 segundos en este ensayo no demuestra que ese modelo funcione con los límites actuales de la app.

Los informes guardan el uso de tokens cuando el proveedor lo devolvió. Con las [tarifas pagadas publicadas por Google](https://aistudio.google.com/docs/pricing), vigentes el 5 de diciembre, la respuesta de 3.8 con uso conocido se estima en USD 0,020678; las cuatro de Flash-Lite suman aproximadamente USD 0,013295, contando los descuentos de caché informados. Esto no es una factura: la cuenta puede usar otra modalidad, los errores no aportaron consumo y su costo queda desconocido. No se afirma que los errores fueran gratuitos.

## Comprobaciones del cambio

- La llamada por defecto conserva exactamente el modelo, contenido y configuración del código anterior. Se contrastó con la función guardada en el respaldo.
- Las pruebas comprueban la elección independiente del modelo, el regreso con la opción vacía, el contrato de salida, las citas fuera de rango, la conservación de errores y la identidad de entradas de la comparación.
- Suite local: **277 aprobadas, 3 omitidas**. Las omitidas requieren condiciones externas; las pruebas locales no certifican calidad científica.
- Verificador de secretos: **5/5**, incluida la imagen construida.
- API e interfaz sanas tras actualizar solo la API; ambas continúan utilizando el modelo anterior cuando corresponde redactar.
- Exportación del catálogo antes y después idéntica: **4 documentos, 704 fragmentos**, mismas versiones y texto.
- Los 207 archivos comprobados del proyecto original y la copia conservada del bloque 41 siguen intactos.

## Dónde queda todo y cómo regresar

El archivo `modelo_respuesta_actual.json`, en la carpeta principal del curso, identifica el respaldo y el estado final. Ese respaldo conserva el bundle anterior, los archivos previos, ambas trazas, las ocho respuestas o errores, sus huellas y una copia del volumen tomada con la API detenida.

La [guía del ensayo](../experimentos/generacion/README.md) explica cómo elegir el modelo y regresar con `MODEL_RESPUESTA=`. También se guardó la imagen anterior como `asistente-investigacion/api:pre-modelo-respuesta-f6a1003` y un archivo de composición para recuperarla sin tocar el volumen. El `LEEME.txt` del respaldo contiene los comandos completos.

La versión conservada del bloque 41 no incorpora este cambio. Sus cifras de ejecución y registro siguen asociadas a su propio código. No se hicieron llamadas nuevas de embeddings, cargas de documentos, modificaciones de secretos ni push.
