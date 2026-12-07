# Bitácora de ajustes

La comprobación de preparación del 7 de diciembre dio **14 de 14 escenarios en dos corridas independientes** y **5 de 5** en el verificador de ejecución, en modo real. Las preguntas, expectativas y fuentes exigidas no se cambiaron. El registro automático conserva su propia medición posterior.

Las filas 1 a 3 corresponden a la API de práctica anterior. Su descripción y sus pruebas se conservan completas en [el histórico](historico/pre_cierre_bitacora_ajustes.md). La fila 4 mide la selección de fuentes del RAG integrado, con las mismas dos notas simuladas y los 14 escenarios. Los papers no participan en estas corridas.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-05: la pregunta sin tilde se abstenía pese a que el dato estaba en la nota | configuración de la pregunta | comparar las dos preguntas de práctica sin distinguir tildes; conservar el texto de la fuente sin cambios | 9 de 12 | 10 de 12 | conservar |
| 2 | Faltaba comprobar si una regla para A2 inventaría respuestas y si otra redacción del intervalo funcionaba | escenarios de control | añadir E-13 y E-14 antes de probar otra regla; la cifra cambia de denominador y no representa una mejora | 10 de 12 | 11 de 14 | conservar |
| 3 | E-06: otra redacción sobre el filtro A2 se abstenía | regla de reconocimiento | tratar cualquier pregunta con «A2» como pregunta sobre el filtro; E-06 pasó, pero E-13 recibió una cita que no contestaba la hora | 11 de 14 | 11 de 14 | descartar |
| 4 | E-07 y E-10 se abstienen porque el plan del modelo deja fuera la tabla del filtro | selección de fuentes | buscar en todo el catálogo cuando la persona no ha delimitado documentos; una propuesta de la IA no crea esa restricción | 12 de 14 | 14 de 14 | conservar |
| 5 | En la primera corrida de preparación E-04, E-06, E-10 y E-13 buscan una fila solo en el título y no encuentran el documento | selección estructurada de tablas | buscar identificadores también en las filas y aceptar tablas contenidas en documentos generales; pruebas con Sensor Y7 y valor 23 | 10 de 14 | 14 de 14 | conservar |
| 6 | E-13 reconoce que falta la hora, pero añade una cita sobre el filtro; las corridas dan 13/14 y 14/14 | contrato de salida | el modelo declara si algún pasaje contesta lo pedido; si no, la aplicación presenta abstención sin fuentes | 13 de 14 | 14 de 14 | conservar |
| 7 | E-13 todavía podía citar otro atributo aunque el dato solicitado no figurara; la segunda corrida terminaba en 13/14 | revisión previa del respaldo | separar la comprobación de cada parte de la pregunta de la redacción, validar referencias y omitir la generación sin respaldo; conservar respuestas parciales y negativas documentadas | 13 de 14 | 14 de 14 | conservar |

## Mediciones del cierre local

- Primera medición real: **10 de 14**. E-02 y E-06 se abstuvieron; E-07 y E-08 encontraron un rechazo 429 del proveedor y devolvieron 503. Se conserva en `docs/evidencia_b41/primera_medicion_cierre.json`.
- Segunda: **12 de 14** tras aclarar el tratamiento de notas simuladas y espaciar cinco segundos las consultas. Se cambiaron dos aspectos juntos: esta medición no demuestra el efecto aislado de cada uno. E-07 y E-10 siguieron fallando. Se conserva en `docs/evidencia_b41/segunda_medicion_cierre.json`.
- El diagnóstico de la pregunta compuesta mostró que el modelo proponía solo `plan_transito.txt` como fuente exclusiva. La pregunta no había excluido la tabla. Sin ella, el generador no recibió el filtro y se abstuvo. Se conserva en `docs/evidencia_b41/diagnostico_compuesta.jsonl`.
- Tercera: **14 de 14**, manteniendo la pausa y el prompt de la segunda corrida y cambiando únicamente la selección de fuentes. Se conserva en `docs/evidencia_b41/tercera_medicion_cierre.json`.

La corrección no añade respuestas prefijadas. Una pregunta abierta busca también en los demás documentos del catálogo activo; las menciones explícitas siguen delimitando fuentes. Los catálogos no se mezclan entre sí. Las dos pruebas nuevas usan otros nombres y valores para comprobar que la solución no depende de A2 ni de diez minutos.

## Preparación de la entrega, 7 de diciembre

La primera corrida del código elegido dio 10/14 y el verificador 3/5; la segunda corrida no coincidió con la primera. El plan derivaba algunas consultas a la lectura estructurada, pero la selección solo buscaba el tema en títulos. Además, un archivo con una tabla podía quedar excluido por no estar clasificado como archivo de tipo tabla. Las trazas mostraron que el generador no recibió las filas en esos casos.

Se corrigió ese límite de selección, sin cambiar expectativas ni incorporar respuestas prefijadas. Cuatro pruebas aisladas comprueban una fila con otro identificador, las clasificaciones del documento y una fila ausente. Después, las dos corridas nuevas dieron 14/14 y el verificador 5/5. Los archivos [antes](evidencia_b41/preparacion_20261207_antes.json) y [después](evidencia_b41/preparacion_20261207_despues.json) conservan ambas mediciones completas. La coincidencia se refiere a los criterios de los escenarios; la redacción del modelo puede variar.

## Límites

Los escenarios usan dos notas de ensayo y no demuestran una mejora científica sobre los tres papers y la tabla. Las dos consultas científicas conservadas de la versión base incluyen una respuesta correcta y otra parcial; no se convierten en aprobadas por estas mediciones del curso.

E-13, la hora de A2 ausente, se conserva como control; no se cambió a una respuesta sobre el filtro. Las fallas del proveedor se registran como disponibilidad y no como información científica ausente.

## Contrato de abstención

Al generar el registro con `e196a02`, las dos corridas dieron 13/14 y 14/14; el verificador quedó en 3/5. La respuesta fallida reconocía que faltaba la hora, pero añadía información y una cita sobre el filtro. Se conserva en [la medición previa](evidencia_b41/abstencion_previa_20261207.md).

La salida estructurada añade `responde_pregunta`: una respuesta que solo explica la ausencia del dato no debe declararse respaldada por otro atributo del objeto. Si ese estado es falso, la presentación devuelve la abstención sin citas, aunque el texto del modelo incluyera una. Se probaron otros atributos y casos de no detección documentada para distinguirlos de un dato ausente. La comprobación posterior dio dos corridas de 14/14 y verificador 5/5, sin cambiar expectativas. El generador conserva su repetición independiente en el registro.

## Revisión previa de evidencia

El componente nuevo se ensayó primero con veinte pruebas aisladas y un defecto de rango de referencias en una copia. Ocho sondas reales de contexto fijo pasaron, incluidas tres repeticiones de la hora ausente, preguntas parciales y una no detección. Después, el recorrido completo de la imagen 0.8 dio dos corridas de 14/14 y el verificador 5/5, conservando las preguntas y expectativas. La [medición previa al registro](evaluaciones/revision_evidencia_20261207/ejecucion_previa.json) conserva ambas corridas.

El nuevo control revisa cada parte antes de redactar y puede desactivarse con `RAG_VERIFICAR_EVIDENCIA=0`. Si ninguna parte tiene respaldo, no llama al redactor. Los errores del proveedor o del contrato son errores técnicos. No se reindexaron los papers ni se añadieron respuestas prefijadas. La revisión usa un modelo y no garantiza por sí sola la corrección de toda respuesta científica. Su [contrato y evidencia](revision_evidencia.md) quedan separados de la medición final que genere el registro.

## Disponibilidad durante la generación del registro

La generación con `92ccedf` y cinco segundos entre escenarios dio 13/14 y 14/14, con verificador 3/5. El único fallo fue HTTP 503 en E-05: la API registró 429 del proveedor sin marcar cuota diaria. E-13 se abstuvo correctamente en las dos corridas. Se conserva [el intento completo](evidencia_b41/revision_evidencia_429_20261207.md). Se prepara una única repetición con veinte segundos entre preguntas, sin cambiar la lógica ni los criterios. La pausa reduce la frecuencia de solicitudes; no demuestra capacidad bajo carga ni elimina la dependencia del proveedor.
