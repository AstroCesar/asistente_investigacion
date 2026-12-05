# Recuperación diversa y revisión estándar de catálogos

Esta iteración se mantiene en la copia local de 8093. Se conservó el estado anterior en `_respaldo_pre_diversidad_20261205_be30d7b6`, sin incluir la clave ni modificar los papers.

## Qué cambió en la recuperación

La selección reserva apartados diferentes antes de repetir uno. Evita gastar sitios en texto idéntico o en un vecino que ya se incluirá como contexto. Las tablas con valores distintos no se descartan por parecerse. Un fragmento que contiene un resumen y otro apartado no se elimina por completo: se conserva su información nueva.

Las siglas se derivan de definiciones expresas del documento. Una sigla con sentidos incompatibles no se expande. Sus equivalencias se aplican al documento que las define, sin trasladarlas a otro catálogo o estudio.

Las reformulaciones de una consulta se promedian dentro del canal semántico, para que añadir reformulaciones no multiplique su peso frente a la búsqueda de palabras. Los documentos propuestos por el planificador tienen prioridad de contexto, sin excluir a los demás candidatos ni aumentar el número total de sitios. En la reproducción guardada los cupos fueron 11 para la fuente propuesta y 3 para cada una de las otras tres: 20 en total.

Se usa el resumen completo identificado en la estructura cuando existe. Ese contenido no vuelve a consumir un sitio si un fragmento está completamente cubierto por él. Se preservan los fragmentos que también contienen información de otra sección.

No se añadieron listas de cúmulos ni respuestas por frase. El código no contiene los nombres de los casos buscados.

## Cómo se midió

Se congelaron las consultas, los candidatos y los rankings de una reproducción de la pregunta compartida por el autor. Esta captura usó embeddings de consulta, sin pedir una respuesta al modelo. Las pruebas posteriores de selección se repitieron localmente con esos mismos datos.

La diversidad sola no recuperó los dos pasajes esperados. Se conservaron las variantes intermedias, incluidas las que no mejoraron el resultado. La expansión de siglas por sí sola tampoco bastó; se revisó el equilibrio entre canales y el reparto de contexto. Un bono adicional por títulos no fue necesario y se descartó.

Con la selección final, la reproducción controlada incluyó el pasaje que menciona NGC 6717 como excepción de la muestra y el que menciona Ruprecht 106 como posible cúmulo masivo sin poblaciones múltiples. En el contexto inicial faltaban ambos. Este resultado pertenece a esa reproducción y no garantiza que todo plan futuro seleccione siempre lo mismo.

Las [consultas y candidatos iniciales](diversidad_20261205/recuperacion_antes.json) y el [contexto posterior local](diversidad_20261205/contexto_despues_local.json) se conservan para revisar el recorrido.

## Respuesta científica: todavía parcial

Se hicieron dos repeticiones de la pregunta en la app. La [primera](diversidad_20261205/respuesta_real.json) dejó de abstenerse, pero afirmó de forma demasiado categórica que NGC 6717 no presenta el fenómeno. Se ajustó entonces la pauta general para delimitar muestras, diferenciar falta de detección de imposibilidad física y contestar solo las partes respaldadas.

La [segunda respuesta](diversidad_20261205/respuesta_con_matices.json) delimitó la muestra de CAPOS y citó las fuentes, pero no desarrolló todos los casos ni resolvió el motivo solicitado. Se conserva como **parcial**. No se considera corregida toda la respuesta científica por haber mejorado la recuperación.

El texto de reproducción es el compartido en el chat; no se dispone de un registro interno de la petición original del usuario. Los estados HTTP de los archivos nuevos corresponden a las repeticiones que sí se ejecutaron.

## Revisión estándar con material nuevo

Cada nueva carga prepara y conserva una revisión local ligada a su versión. Se comprueban el mapa de fragmentos, los apartados reconocibles, la forma de las tablas y hasta tres sondas léxicas del propio documento. La API la expone como `revision_recuperacion`. Los documentos de índices anteriores se revisan localmente al solicitar su informe, sin recalcular los vectores.

El mismo control puede ejecutarse sobre cualquier catálogo compatible:

```powershell
docker compose exec -T api python -m servicio.revision_recuperacion
```

El [informe final del catálogo](diversidad_20261205/revision_estandar_catalogo_v3.json) comprobó 3/3 sondas en cada uno de los cuatro documentos y no registró incidencias mecánicas. Consumió cero llamadas al proveedor. Se conservaron los informes previos: ayudaron a detectar que el verificador no reconocía encabezados cortos ni la pertenencia de algunas filas de tabla, y se corrigió ese reconocimiento.

Este informe no evalúa la interpretación científica del modelo ni la calidad de los embeddings. Sus sondas usan títulos y palabras del propio archivo; no sustituyen preguntas independientes con resultados esperados. Una carga con incidencias queda marcada para revisión y sigue disponible; no se presenta como validada científicamente.

## Pruebas y configuración

Las [pruebas locales](diversidad_20261205/pruebas_locales.md) dieron 239 aprobadas y 3 omitidas. Cubren diversidad de apartados, documentos con siglas iguales y sentidos diferentes, tablas con valores distintos, conservación de fragmentos mixtos, presupuestos, reporte automático y aislamiento entre catálogos.

La revisión final añadió un caso con solo un sitio por fuente. El mínimo por documento podía inflar el presupuesto; ahora se retira ese exceso sin eliminar fuentes. Se conservó una corrida intermedia fallida al intentar otra forma de repartirlo, y el reparto medido de 11 + 3 + 3 + 3 sigue siendo el mismo. El control de secretos dio 5/5 en ambas imágenes; sus salidas están en esta misma carpeta de evidencias.

Se encontró además que las pruebas podían heredar el modo real de `.env`. `conftest.py` aísla esa configuración antes de recoger los tests: desactiva la carga de dotenv, mantiene vacía la clave y usa el modo simulado por defecto. Los tests que necesitan otro modo lo declaran explícitamente. Esto no modifica el archivo de configuración de la app.

Se mantuvieron los cuatro documentos y 704 fragmentos. No se reindexó el catálogo. El siguiente trabajo pendiente es la cobertura y el alcance de las respuestas científicas parciales, sin convertir las excepciones de este caso en reglas fijas.
