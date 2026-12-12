# Diagnóstico de las consultas del RAG

La API de esta entrega guarda una traza por cada consulta aceptada en `POST /consultas`. La interfaz publicada en 8080 usa esa misma ruta de la API de 8000. La traza se escribe al terminar, también cuando hay una excepción, y conserva su identificador y fecha UTC.

En `compose.yaml`, `TRAZAS_HABILITADAS` activa este registro y `TRAZAS_DIRECTORIO` señala `/datos_rag/trazas`. Esa carpeta pertenece al volumen del catálogo: se conserva al apagar normalmente la composición. La captura está **desactivada por defecto**, aquí y fuera de esta composición, porque la traza guarda la pregunta entera. Para activarla, arranca con `TRAZAS_HABILITADAS=1 docker compose up -d api`, y vuelve a recrear la API sin esa variable cuando termines de diagnosticar.

## Qué se conserva

- La pregunta original y las huellas del código del servicio.
- El catálogo, sus versiones activas y el plan interpretado.
- Las fuentes candidatas, las consultas, los candidatos y sus rankings.
- La selección final y el contexto original.
- El contenido exacto enviado al generador, incluidos sus focos literales y la instrucción utilizada.
- El texto devuelto por el modelo y la respuesta preparada por la API.

Las etapas se copian al capturarlas: modificar después un candidato no reescribe lo que ocurrió antes. Las consultas concurrentes usan registros separados. Las operaciones locales de inventario se identifican como tales y no simulan una respuesta del modelo.

No se copian variables de entorno, clientes del proveedor ni cabeceras de autenticación. Para errores se guardan los nombres de sus tipos, sin sus mensajes internos. Los textos que la persona consulta y los pasajes de su catálogo sí forman parte de la traza. Los registros completos permanecen en el volumen local, fuera de Git. La captura no consulta al proveedor y no recalcula embeddings.

## Cómo leer una consulta

Desde la raíz de esta copia:

```powershell
docker compose exec -T api python -m servicio.trazas
```

El resumen muestra la última consulta del catálogo activo, sus etapas, plan, fuentes de contexto y respuesta. Para buscar otra, usa su identificador:

```powershell
docker compose exec -T api python -m servicio.trazas --id IDENTIFICADOR
```

Sustituye `IDENTIFICADOR` por los 32 caracteres que aparecen en el resumen. `--catalogo nombre` permite consultar los registros de otro catálogo conservado en ese volumen. Añade `--completa` para leer candidatos, rankings y todo el contexto cuando sea necesario. El resumen sirve para empezar sin copiar un archivo grande al chat.

Si no hay registros, el comando informa `sin_trazas` y termina con código 1. Para consultar una traza guardada no se necesita conexión, clave ni cuota del modelo.

## Cómo usar el diagnóstico

Con la revisión previa activada, consulta primero `entrada_revision_evidencia` y `revision_evidencia`. Esta etapa identifica las partes respaldadas y las ausentes. Un estado insuficiente termina sin `entrada_modelo`, porque no se llama al redactor. Los números de los pasajes aprobados conservan su referencia original aunque el contexto final contenga menos fragmentos.

Comprueba primero si la evidencia esperada llegó a `entrada_modelo`. Si faltó, revisa la selección y los candidatos. Si estaba presente y la respuesta la omitió o cambió su alcance, examina `salida_modelo`. Después compárala con `respuesta_api` para distinguir la generación de la presentación.

Una traza completa no certifica que la respuesta sea correcta. Permite localizar el fallo de esa petición normal sin volver a hacerla. No hace falta ejecutar la batería científica cada vez que se incorpora una pregunta.

## Comprobación del 5 de diciembre

Las pruebas locales dieron 259 aprobadas y 3 omitidas. Siete pruebas nuevas cubren la petición HTTP, el contexto exacto, errores sin mensajes del SDK, consultas locales, concurrencia, fallos de escritura y lectura sin proveedor.

Se ejecutó una sola petición normal sobre poblaciones múltiples desde la interfaz. Respondió HTTP 200 y guardó nueve etapas, 488 candidatos y 23 pasajes para el modelo. La traza confirmó que llegaron la excepción de NGC 6717, sus dos miembros de alta señal/ruido y el caso de Ruprecht 106. La respuesta enumeró ambos objetos y distinguió no detectar de demostrar inexistencia. Se conserva como una repetición satisfactoria, sin reemplazar los ensayos parciales anteriores ni demostrar estabilidad con otras preguntas.

El [resumen de la petición](trazas_20261205/consulta_real.json) conserva su respuesta y el identificador. El registro completo se guardó en el volumen y en el respaldo local de esta iteración. Si el disco no permite guardar una traza, la app conserva su respuesta y escribe un aviso: ese aviso indica que faltará evidencia del diagnóstico.

## Relación con el bloque 41

Estas trazas son una ayuda de diagnóstico. No sustituyen `docs/registro_ejecucion.md`, su zona automática, sus tres secciones manuales ni los verificadores del curso. Tampoco trasladan las cifras de la versión anterior a este código. La separación de versiones y las condiciones para entregar están en [el control de alcance](control_bloque41.md).
