# Prueba local de integración del RAG

Este laboratorio conecta la carga de TXT y Markdown con Chroma y Gemini. Es una copia de trabajo; el proyecto `asistente_investigacion` sigue en su carpeta original, con el estado anterior. El respaldo completo está en `../_respaldo_pre_rag_20261203_173558`, con un inventario de huellas para comprobar que podemos volver a él.

## Qué cambia en esta copia

Con `MODELO=real` y `RAG_HABILITADO=1`, la carga guarda fragmentos y vectores en Chroma. `fragmentos_indexados` deja de ser cero. Una capa prepara hasta dos consultas complementarias en inglés y conserva también la pregunta original para buscar sin perder identificadores como Ton_2. Se recuperan pasajes, vecinos y resúmenes del catálogo activo. La respuesta se redacta usando siempre la pregunta original. Las preguntas abiertas pueden citar varios archivos; mencionar un archivo o un año que identifica un único paper permite restringir la fuente.

Gemini devuelve la respuesta y los números de los pasajes usados. La aplicación comprueba esos números y adjunta los extractos originales en evidencias; no pide al modelo que copie fórmulas o tablas. Si faltan datos o se cita un número inexistente, devuelve la abstención habitual. Esta comprobación garantiza la procedencia del extracto, pero no demuestra por sí sola que todas las afirmaciones estén implicadas por él; el investigador debe revisar el pasaje y la fuente.

`ProveedorGoogle` concentra los embeddings y la generación en `servicio/rag.py`. Un cambio futuro a embeddings locales requiere implementar ese proveedor y crear otro índice; los vectores de modelos distintos no se mezclan.

## Catálogos y persistencia

Los catálogos se guardan como colecciones distintas en el volumen Docker `investigacion-laboratorio-rag_indice_rag`. El catálogo de ensayo contiene solo las notas inventadas; `cumulos-prototipo` contiene los papers y la tabla. Una consulta busca únicamente en la colección seleccionada al arrancar. Todavía no hay selector de catálogo en la pantalla ni combinación de colecciones.

Si se carga otra vez un archivo idéntico, se reutilizan sus fragmentos sin volver a pedir embeddings. Un archivo con el mismo nombre reemplaza los fragmentos anteriores dentro del catálogo elegido. Su identificador se conserva en ese catálogo. El nombre de archivo sigue siendo la fuente mostrada.

La tabla del catálogo tiene 188 registros y 45 columnas repartidas en nueve secciones. Se reúnen los campos de un mismo `Cluster Name`, manteniendo cada encabezado y sus unidades. No se rellenan los valores vacíos ni se calculan valores nuevos. Las tablas de otros formatos conservan sus encabezados por fila. Los archivos originales no se modifican y no se extrae nada de PDF.

## Cómo probarlo en este equipo

Los comandos se ejecutan desde la raíz de esta carpeta de laboratorio en PowerShell. Necesitas Docker Desktop y los puertos 8090 y 8091 libres. Se usa el entorno Python que ya tiene las dependencias del proyecto. El lanzador lee la configuración de un `.env` local o, si no existe, del proyecto original; nunca imprime la clave ni la copia a la imagen.

```powershell
$pythonRag = 'D:\Proyectos\Curso_Skillnest_IA\asistente_investigacion\.venv\Scripts\python.exe'
& $pythonRag gestionar_laboratorio.py up --catalogo cumulos-prototipo
& $pythonRag probar_catalogo_propio.py
```

La interfaz queda en `http://127.0.0.1:8091` y la documentación de la API en `http://127.0.0.1:8090/docs`. `/salud` muestra el catálogo y `modelo_activo: real`; ese estado comprueba la configuración local, no hace una llamada de pago para validar la cuota. Los errores de conexión o cuota devuelven 503, sin activar el respaldo en silencio.

Para volver a indexar los archivos preparados, usa `probar_catalogo_propio.py --cargar`. Para repetir las notas de ensayo, arranca con otro catálogo, por ejemplo `ensayo-rag`, y ejecuta `prueba_rag_real.py`. Ese script conserva las 14 preguntas y expectativas originales.

Para apagar:

```powershell
& $pythonRag gestionar_laboratorio.py down
```

El apagado conserva el índice. No uses `down -v`: esa opción elimina el volumen. Si quieres volver al estado previo del proyecto, puedes trabajar directamente en `../asistente_investigacion`; esa carpeta no recibió estos cambios.

## Qué se está midiendo

Los resultados de las notas quedan en `evidencia_rag_ensayo.json`; la primera corrida fallida por un esquema JSON incompatible se conserva en `evidencia_rag_fallo_esquema.json`. Una corrida posterior logró 14/14 y una repetición dejó un 503 aislado que no se reprodujo en la consulta siguiente. Se añadieron reintentos acotados y registro del tipo de error, sin valores de credenciales.

El proveedor gratuito limitó la carga a 100 textos de embeddings por minuto. Por eso la indexación reserva un máximo de 80 textos por ventana y espera cuando corresponde. La espera ocurre al cargar archivos; volver a abrir el índice no vuelve a calcular sus vectores.

Para el modelo real, la comprobación de repetición compara el estado HTTP, los criterios de contenido ya definidos, las fuentes y los errores. No exige frases idénticas. Una prueba cambia el dato de 42 a 43 para comprobar que una variación de contenido sí se detecta; el modo simulado conserva la comparación literal anterior.

Estos resultados pertenecen al laboratorio. Los registros previos del Bloque 41 describen la API original y no se presentan como evidencia de esta integración. Cuando se elija la versión definitiva, habrá que actualizar su bitácora y regenerar el registro con ese código.

La implementación del cliente sigue la [documentación oficial del SDK de Google](https://googleapis.github.io/python-genai/) para embeddings y salida JSON estructurada.

## Resultado del catálogo propio

Los cuatro archivos quedaron indexados: 107 fragmentos del paper de Tonantzintla 2, 251 de CAPOS, 149 de VVV-CL001 y 197 de la tabla organizada por objeto. Se abrieron de nuevo después de recrear el contenedor sin volver a calcular embeddings.

La última prueba del catálogo dio 6/6: tres preguntas dirigidas a papers, un dato con error de la tabla, una pregunta abierta que reunió varios artículos y una abstención fuera del catálogo. Las cifras se contrastaron con los Markdown antes de escribir las expectativas. El JSON de evidencia contiene respuestas, fuentes y pasajes originales.

La primera prueba científica dio 2/5. Los cambios en recuperación y citas se hicieron sin cambiar los valores esperados. La salida no se presenta como una garantía de exactitud científica universal: son seis preguntas de aceptación de este catálogo.

La integración sigue en esta copia. La bitácora y el registro formales del Bloque 41 del proyecto original siguen pendientes de actualizar cuando se elija el código definitivo. No se hizo commit ni push.

## Estado al cerrar el primer ensayo

La prueba final de las notas dio **13/14**, con E-07 (intervalo y filtro juntos) todavía intermitente. Hubo una corrida anterior de 14/14, pero no se usa para ocultar la regresión de la versión final. El catálogo propio dio **6/6**, incluida una pregunta abierta con varias fuentes. Los JSON guardan ambas mediciones y el caso pendiente.

El índice se copió, con la API detenida, a `datos_rag_respaldo/`; también se conserva el volumen de Docker. El laboratorio quedó apagado. Se comprobaron por huella los 207 archivos del proyecto original y no cambió ninguno. El respaldo previo incluye además los cuatro Markdown del catálogo.

La integración permite probar preguntas naturales, cargar el catálogo propio y conservarlo tras reiniciar. Antes de llevarla al proyecto principal queda estabilizar E-07, repetir los verificadores de la actividad y preparar el registro con el código definitivo. Esta copia no se presenta todavía como cierre aprobado del Bloque 41.

## Corrección de E-07, 3 de diciembre de 2026

El diagnóstico mostró que los pasajes con los dos datos llegaban al modelo, pero este se abstenía. La preparación de búsqueda había interpretado la palabra «tomas» como entrada de agua, fuera del ámbito de las notas. Se añadió una descripción breve de las fuentes activas al preparador y se aclaró que los datos simulados de una nota permiten responder sobre esa práctica, sin afirmarlos como una observación real. No se añadieron respuestas fijas ni se cambiaron las expectativas.

Con el ajuste pasaron tres repeticiones de E-07, otra redacción y dos controles: una pregunta compuesta con una hora ausente y otra fuera del catálogo. Después de abreviar el aviso de práctica se ejecutaron de nuevo los 14 escenarios originales: **14/14**, incluido E-07. Las 162 pruebas locales pasaron, con tres omisiones explícitas del modelo real en el entorno unitario sin clave.

La evidencia está en `e07_comprobacion.json` y `evidencia_rag_ensayo.json`. Son mediciones sobre este conjunto; no garantizan que cualquier pregunta futura funcione. Se probaron juntos los cambios de interpretación y alcance de práctica; no se aisló cuánto aportó cada instrucción. La revisión y el registro definitivo del Bloque 41 se harán cuando elijamos qué llevar a la carpeta principal.

## Preguntas sobre los archivos cargados, 3 de diciembre de 2026

Se añadió una consulta al inventario completo del catálogo activo. La IA interpreta si la persona pregunta por documentos y sus metadatos o por resultados científicos dentro de ellos. El programa cuenta los artículos y autores a partir de ese inventario, sin contar fragmentos como si fueran papers. Para consultar años, títulos o comparar metadatos, el modelo recibe las cabeceras de los documentos seleccionados. Las consultas científicas siguen usando recuperación de pasajes y generación con fuentes.

La pregunta original «cauntos papers hay en el rag del survey CAPOS?» devuelve dos artículos de la serie CAPOS cargados: el de 2022 y el de 2025. El catálogo completo contiene tres artículos y una tabla. El paper de Geisler de 2025 tiene 15 autores en su cabecera. Estos conteos describen lo cargado, no toda la producción del survey.

La primera prueba dio 6/7: el preparador interpretó «más antiguo» como un tema. Se aclaró cómo separar los identificadores de un documento de las operaciones sobre sus metadatos. Al repetir las mismas siete preguntas, pasaron 7/7: artículos de CAPOS, total de papers, total de archivos, cantidad de autores, nombres de autores, artículo más antiguo y cantidad de cúmulos estudiados en CAPOS. Esta última pregunta mantuvo la recuperación científica y respondió 18 cúmulos con la fuente de 2025. Ambas corridas se conservan en `evidencia_inventario_primera.json` y `evidencia_inventario.json`.

Las 24 pruebas locales de persistencia e inventario pasaron. Incluyen actualizaciones, documentos repetidos con el mismo DOI, tablas excluidas del conteo de artículos y listas de autores ausentes. Si una lista de autores no está disponible, se informa; no se presenta como cero. La lectura actual espera cabeceras Markdown con campos de una línea como los de este catálogo; identifica los artículos por su DOI. Archivos sin esa cabecera o sin DOI requieren ampliar la descripción de sus metadatos antes de prometer el mismo comportamiento.

El índice existente se conservó sin recalcular embeddings. Los 207 archivos del proyecto original volvieron a comprobarse por SHA-256 y no cambió ninguno. El respaldo anterior al inventario está en `../_respaldo_pre_inventario_20261203_185116`. No se hizo commit ni push. La app queda encendida en http://127.0.0.1:8091 con el catálogo `cumulos-prototipo` para continuar las pruebas manuales.

## Límite diario durante una consulta manual

La pregunta «cual es el globular cluster mas metal poor del survey capos?» recibió un 503. Al repetirla con diagnóstico por etapa, la preparación respondió en cinco segundos y el paso de embeddings falló con un 429. El proveedor confirmó `RESOURCE_EXHAUSTED`, la cuota `EmbedContentRequestsPerDayPerUserPerProjectPerModel-FreeTier`, un límite de 1.000 y una espera de 35.370 segundos en ese momento. La búsqueda no llegó a recuperar pasajes ni a generar una respuesta científica.

Se corrigió el mensaje para distinguir cuota diaria, límite temporal, acceso rechazado y falta de disponibilidad del proveedor. Los registros guardan tipo y código del error, sin imprimir el mensaje externo ni credenciales. El SDK ya no repite los 429; la espera y el segundo intento de embeddings se conservan para límites temporales, pero se omiten cuando el proveedor identifica una cuota diaria. El respaldo anterior está en `../_respaldo_pre_error_cuota_20261203_1a753c07`.

Las 174 pruebas locales pasaron, con tres omisiones del modo real sin clave. Se comprobó el aviso HTTP de cuota con un proveedor simulado y que no se espere ni se vuelva a llamar a embeddings ante un rechazo diario. La imagen del laboratorio quedó actualizada y ambos servicios arrancaron sanos. No se volvieron a gastar solicitudes para repetir el rechazo diario; queda pendiente probar la pregunta científica cuando se restablezca la cuota. El índice persistente sigue guardado. La evidencia resumida está en `diagnostico_cuota_capos.json`.

## Consulta por la lista de cúmulos de CAPOS, 4 de diciembre de 2026

El autor informó una abstención para «listame los cumulos globualres de capos?». En la comprobación posterior, el preparador interpretó la pregunta como contenido científico y propuso búsquedas sobre los cúmulos del survey. Al repetir el recorrido, los embeddings siguieron rechazados por la cuota diaria. No se conservó el contexto del primer intento, así que no se afirma que su causa exacta haya quedado demostrada.

Se encontró una limitación verificable de recuperación: los papers conservaban sus tablas por filas y cada búsqueda traía como máximo ocho resultados por subconsulta. Eso no asegura reunir los 18 objetos de la tabla de CAPOS. Se añadió la reunión de filas contiguas con el mismo encabezado dentro de la misma versión activa del documento. El contexto conserva el encabezado y la presentación anterior de la tabla, y elimina repeticiones del mismo bloque. No se modificó el catálogo ni se recalcularon embeddings.

La reunión se limita a 24.000 caracteres por tabla. Si la tabla excede ese tamaño, el contexto indica `tabla_completa=false`; las instrucciones impiden presentar esa selección como una lista completa o su extremo como un extremo global. Las tablas agrupadas por objeto conservan su tratamiento previo; esta corrección no convierte cualquier consulta sobre una tabla grande en una comparación completa.

Las 181 pruebas locales pasaron, con tres omisiones del modo real sin clave. Las nuevas pruebas comprueban recuperar 18 filas desde una selección de ocho, evitar duplicaciones, conservar signos y unidades, detenerse entre tablas independientes y marcar el límite de contexto.

Se hizo además una prueba real de componente: se seleccionó explícitamente la Tabla 1 del índice persistido y se entregó al modelo la pregunta original con errores de escritura. Respondió los 18 nombres esperados con `geisler_2025_capos.md` como fuente, sin agregar otros cúmulos. Esa selección explícita no es una prueba de búsqueda semántica desde la interfaz; el recorrido completo sigue pendiente de que se restablezca la cuota. La evidencia está en `evidencia_lista_capos.json` y el procedimiento en `../probar_lista_capos.py`.

El respaldo previo está en `../_respaldo_pre_listas_tablas_20261204_26f971d0`. Los cambios quedaron aplicados en la app de laboratorio. No se hizo commit ni push ni se modificó el proyecto original.

## Inicio de la sesión del 4 de diciembre

Después de iniciar Docker se levantó el laboratorio con `cumulos-prototipo`. Los tres artículos, la tabla y los 704 fragmentos seguían en el índice persistente; no se volvieron a cargar. Ambos servicios quedaron sanos.

Se hizo una sola consulta desde la interfaz: «dime el cumulo goublar de capos mas metla poor?». Esta vez completó la búsqueda con HTTP 200 y respondió «NGC 6293», citando `geisler_2025_capos.md`. El resultado coincide con la afirmación explícita del artículo sobre su cúmulo más pobre en metales. El proveedor permitió embeddings en esta prueba. La evidencia completa está en `prueba_inicio_20261204.json`. La lista de 18 objetos todavía necesita su repetición completa desde la interfaz; su prueba previa fue de componente.

## Primera evaluación con las 20 preguntas acordadas

El 4 de diciembre se ejecutó el cuestionario aprobado por el autor desde la interfaz, sin modificar la búsqueda durante la ronda. Las 20 consultas devolvieron HTTP 200. La revisión de las respuestas contra los archivos locales dio 14 satisfactorias, cinco parciales y una fallida. Esta valoración la hizo el asistente y queda disponible para revisión del autor.

La lista completa de CAPOS no quedó resuelta desde la interfaz: la respuesta dio el total de 18 pero solo nombró tres. La comparación de los tres valores de metalicidad de Ton 2 se abstuvo pese a estar disponibles. Las preguntas con edad ausente en la tabla y uranio no reportado sí se abstuvieron correctamente. Otras respuestas necesitan completar la descripción de los documentos, el método de CaT, unidades o la distinción entre sesgo de ASPCAP y diferencias físicas de abundancia.

El informe, los criterios previos y las 20 respuestas con sus extractos están en `evaluaciones/catalogo20_20261204T205915Z/`. El procedimiento está en `../evaluar_busqueda20.py`. Se conservaron las respuestas originales y se escribió la revisión en archivos separados. Las huellas de código y catálogo confirman que no cambiaron durante esta primera ronda. No se hicieron ajustes de recuperación ni generación después de medir; el resultado sirve como referencia para los siguientes cambios.

## Ajustes posteriores de búsqueda

Después de guardar la primera ronda se corrigieron la selección de varias fuentes y la recuperación de tablas. Se añadió búsqueda por palabras e identificadores combinada con los rankings semánticos, contexto repartido por fuente y selección de tablas por leyenda, encabezado y universo. Se conserva el resumen de los artículos para evitar perder resultados globales frente a sus antecedentes. El índice se reutilizó sin volver a calcular embeddings de los documentos.

Hubo regresiones durante los ajustes, que quedaron guardadas: falta de distancia de VVV-CL001, confusión de una muestra de CAPOS con el catálogo general del bulbo y pérdida de fuentes en una lista exclusiva. Los controles posteriores verificaron los casos afectados. El consolidado por última comprobación dio 18 satisfactorias y dos parciales; no corresponde a una sola corrida de 20 sobre la última versión. Las seis preguntas adicionales del agente dieron cinco satisfactorias y una parcial. La suite final pasó 193 pruebas, con tres omisiones de modo real sin clave.

El detalle y las limitaciones están en `mejora_busqueda_20261204.md`. Las respuestas originales, rondas intermedias, controles finales, revisión auxiliar y consolidado se conservaron en `evaluaciones/`. La interpretación de sesgos de medida, las unidades y la semántica de algunos campos siguen necesitando cuidado; no se presenta esta mejora como exactitud científica universal ni como cierre formal del Bloque 41.

## Procedimiento para otro catálogo

Se actualizó la guía del laboratorio en `guia_preparacion_fuentes.md` y se conservó la versión anterior de la API de práctica en `historico/guia_preparacion_fuentes_api_practica.md`. El procedimiento de preparación, selección, carga, comprobación y persistencia está en `procedimiento_catalogos.md`; la plantilla manual para dejar evidencia está en `plantillas/registro_catalogo.md`.

Los documentos distinguen la revisión de un catálogo nuevo de la llegada de otra persona al mismo catálogo. También aclaran que hoy no hay gestión de usuarios ni selector visual, que las pruebas actuales tienen expectativas propias de nuestros archivos y que esos scripts no validan automáticamente cualquier conjunto nuevo. La plantilla queda sin ejecutar. No se cargó ni se cambió el catálogo activo al escribir el procedimiento.
