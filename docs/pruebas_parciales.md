# Plan de pruebas parciales

Esta tabla nació con la API de práctica y las partes reutilizables del RAG del Gate 2, que entonces eran dos recorridos separados. En el laboratorio posterior, la carga ya se conecta a un catálogo persistente. Se conserva la comprobación histórica del bloque 39 y se añade la pieza nueva de contexto por párrafos. Las pruebas parciales comprueban cada pieza sin red, Docker, claves reales ni índice persistente.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| configuración (`servicio.config`) | variables `API_KEY` y `ENTORNO` | entorno, estado de clave o clave de texto; error sin secreto si falta | `monkeypatch` con valores falsos | tests/parciales/test_configuracion.py | omitir el error cuando falta `API_KEY` | sí |
| carga temporal (`guardar_documento`) | nombre y bytes TXT o Markdown | registro con ID, fuente, estado y contador; error si el archivo no sirve | memoria aislada por prueba | tests/parciales/test_carga.py | decodificar como Latin-1 en vez de UTF-8 | sí |
| respuesta de práctica (`servicio.logica.responder`) | pregunta y texto cargado | pareja de respuesta y lista de fuentes; abstención si no hay respaldo | memoria aislada por prueba | tests/parciales/test_consulta_practica.py | buscar la toma B2 en vez de A2 | sí |
| corte de textos (`preparar_chunks`) | textos, metadatos y tamaño de corte | lista de documentos con contenido y metadatos | ninguno; datos escritos en la prueba | tests/parciales/test_fragmentos.py | quitar el solapamiento entre fragmentos | sí |
| indexación del Gate 2 (`indexar_corpus`) | textos, IDs, metadatos y embeddings | índice con registros nuevos o actualizados; error si no hay un ID por fragmento | Chroma y embeddings falsos | tests/parciales/test_indexacion.py | ignorar cambios en un fragmento ya guardado | sí |
| armado del contexto (`formatear_contexto`) | documentos recuperados | texto numerado y mapa número a fuente | documentos escritos en la prueba | tests/parciales/test_contexto.py | sustituir la fuente real en el mapa de citas | sí |
| filtro de inyección (`filtrar_documentos_sospechosos`) | documentos recuperados | dos listas: limpios y descartados | documentos escritos en la prueba | tests/parciales/test_filtro.py | dejar pasar un documento sospechoso | sí |
| salida del modelo (`texto_respuesta`, `citar_respuesta`) | contenido generado y mapa de citas | texto limpio y respuesta con fuentes válidas o `None` | contenido simulado | tests/parciales/test_salida.py | repetir la fuente por cada cita | sí |
| consulta RAG del Gate 2 (`servicio_rag.responder`) | pregunta, índice, embeddings y modelo | diccionario de respuesta, fuentes y auditoría; abstención segura | índice, embeddings y modelo falsos | tests/parciales/test_consulta_rag.py | llamar al modelo aunque no haya fragmento con fuente | sí |
| contexto por párrafos (`expandir_contexto`) | fragmentos, estructuras de su misma versión y límites | párrafos literales con fuente y ubicación, o contexto anterior si no puede ampliarlo con seguridad | documentos escritos en la prueba | tests/parciales/test_contexto_parrafos.py | devolver solo la semilla y perder el resto del párrafo | sí |
| presentación del RAG actual (`presentar_respuesta`) | respuesta estructurada y fragmentos citados | respuesta y aclaración conservadas con citas válidas; abstención cuando falta respaldo | salidas y documentos escritos en la prueba | tests/parciales/test_presentacion_rag.py | descartar la aclaración cuando no hay una lista de casos | sí |
| revisión previa de evidencia (`revision_evidencia.evaluar`) | pregunta y fragmentos preparados | partes respaldadas o ausentes y referencias válidas; error técnico si el contrato falla | proveedor simulado y datos de sensor | tests/parciales/test_revision_evidencia.py | aceptar una referencia fuera del conjunto recibido | sí |

Ejecuté un defecto por fila sobre una copia mínima con `verificar_defectos.py`. Todos dieron `DETECTADO` con código de salida 0. Estos son los comandos para repetirlos desde la raíz del repositorio:

```powershell
python verificar_defectos.py servicio/config.py 'if not clave:' 'if False:' tests/parciales/test_configuracion.py
python verificar_defectos.py servicio/logica.py 'texto = contenido.decode("utf-8-sig")' 'texto = contenido.decode("latin-1")' tests/parciales/test_carga.py
python verificar_defectos.py servicio/logica.py 'pregunta_filtro = "¿qué filtro figura en la toma a2?"' 'pregunta_filtro = "¿qué filtro figura en la toma b2?"' tests/parciales/test_consulta_practica.py
python verificar_defectos.py indexar_corpus.py 'chunk_overlap=chunk_overlap,' 'chunk_overlap=0,' tests/parciales/test_fragmentos.py
python verificar_defectos.py indexar_corpus.py 'elif previo != (chunk.page_content, chunk.metadata):' 'elif False:' tests/parciales/test_indexacion.py
python verificar_defectos.py recuperacion.py 'citas[numero] = fuente' 'citas[numero] = "sin_fuente"' tests/parciales/test_contexto.py
python verificar_defectos.py logging_rag.py 'if patrones:' 'if False:' tests/parciales/test_filtro.py
python verificar_defectos.py servicio_rag.py 'fuentes = sorted({citas[numero] for numero in numeros})' 'fuentes = [citas[numero] for numero in numeros]' tests/parciales/test_salida.py
python verificar_defectos.py servicio_rag.py 'if not con_fuente:' 'if False:' tests/parciales/test_consulta_rag.py
python verificar_defectos.py servicio/contexto_parrafos.py 'padre = texto[inicio:fin]' 'padre = m.group(0)' tests/parciales/test_contexto_parrafos.py
python verificar_defectos.py servicio/rag.py 'texto += "\n\n" + aclaracion' 'texto += ""' tests/parciales/test_presentacion_rag.py
```

## Comprobación del bloque 39, antes de añadir la pieza nueva

Desde la raíz del proyecto, `python verificar_parciales.py` terminó con **5 de 5 comprobaciones cumplidas**: nueve componentes, nueve archivos con al menos tres pruebas y una de contrato, 38 pruebas parciales aprobadas y nueve defectos detectados. El script de defectos prueba primero la copia sin mutación; solo informa `DETECTADO` cuando esa base pasa y la versión modificada falla por aserciones.

Corrí `python -m pytest tests/parciales -q` dos veces: sin `API_KEY` y con `API_KEY` igual a `valor-falso-solo-para-pruebas`. En ambos casos pasaron las mismas 38 pruebas. Repetí un defecto diferente en configuración, cambiando el estado del modelo para que siempre fuese `True`: fallaron `test_clave_vacia_no_configura_modelo` y `test_contrato_clave_o_error_sin_filtracion`, con código de salida 0 del verificador. También bloqueé `socket.connect`, `socket.connect_ex` y `socket.create_connection` durante pytest: las 38 pruebas pasaron. Es una comprobación sin acceso a red desde el proceso de pruebas; no desconecté físicamente el equipo.

La carga de `.env` del cliente antiguo ahora ocurre al preparar una petición a Gemini, no al importar el módulo. Así, estas pruebas pueden importar `servicio_rag.py` sin leer la clave del equipo. La prueba del orquestador sustituye índice, embeddings, modelo, filtro, contexto y validación de citas; cada una de esas piezas tiene sus propias pruebas donde corresponde. El ejemplo del curso nombra `servicio/cadena.py`, `estado_envio`, `diagnostico.py` y un módulo `contratos.py`; no son archivos de esta arquitectura. Aquí los contratos se comprueban con las funciones `test_contrato*` de los nueve componentes.

En aquella etapa, el RAG trabajaba con su corpus fijo y la conexión entre `POST /documentos` y un índice propio persistente correspondía a la integración posterior. Las cifras históricas describen ese código. Estas pruebas tampoco demuestran que una afirmación del modelo sea verdadera: comprueban la forma de los datos, las citas permitidas y las decisiones de cada pieza. La comprobación del respaldo científico corresponde a las pruebas de integración y evaluación.

## Ampliación del laboratorio: contexto por párrafos

La pieza nueva tiene dieciséis pruebas parciales, incluida una de contrato. Comprueban texto literal y ubicación, fuente y versión, preservación de advertencias, alcance de la propiedad comparada, ambigüedad, límites, tablas y duplicados. El defecto provocado recorta el párrafo a la semilla: la copia sin defecto pasa y ocho pruebas fallan tras introducirlo. El verificador lo detectó con código de salida 0.

Otras dos pruebas de integración utilizan un índice temporal y un proveedor falso. Comprueban las opciones activada y desactivada, la conservación de documentos y la ausencia de llamadas adicionales de generación o embeddings de documentos. La opción sigue desactivada en la aplicación que está funcionando; su respuesta con proveedor real está pendiente por cuota diaria agotada. El cierre conservado del bloque 41 no se modificó.

## Corrección del 6 de diciembre: aclaración sin lista de casos

Un diagnóstico real mostró los valores solicitados dentro de `aclaracion`, pero el presentador solo conservaba ese campo cuando había casos enumerados. Se corrigió la presentación para conservarlo también en respuestas normales con citas válidas. No se convierte una respuesta vacía, sin evidencia o con citas inexistentes en una respuesta documentada.

La pieza tiene siete pruebas parciales, incluida una de contrato. Al introducir en una copia el defecto de volver a descartar la aclaración, falló la prueba de contrato y el verificador informó `DETECTADO`. La comprobación de párrafos con generación real de ese día se registra aparte: no se activó tras observar una regresión científica.

## Ampliación: revisión de evidencia

Se añadieron veinte casos aislados del nuevo componente. La prueba de contrato comprueba estados coherentes, partes originales y referencias válidas. El SDK se sustituye por un proveedor falso; no se leen claves ni se necesita red. Al retirar la comprobación de rango de referencias, la copia base pasó y el defecto fue detectado por `test_referencia_inexistente_rechazada_antes_de_redactar`.
