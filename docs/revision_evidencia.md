# Revisión de evidencia antes de redactar

Agregué esta etapa porque E-13 seguía siendo frágil. La app reconocía que las notas no daban la hora de A2, pero a veces añadía una cita sobre su filtro. Esa cita no respondía la pregunta.

Separé la revisión del respaldo de la redacción. La comprobé el 7 de diciembre: las dos corridas finales dieron 14/14, con ejecución 5/5 y registro 6/6 en el código 51d8329.

## Cómo funciona

El componente servicio/revision_evidencia.py recibe la pregunta original y el mismo contexto preparado para el modelo. Usa MODEL_NAME para revisar cada parte y devuelve si tiene respaldo, junto con los números de sus fragmentos.

La aplicación comprueba que las partes salgan de la pregunta y que las referencias existan. Con eso distingue tres situaciones:

- Si ninguna parte tiene respaldo, devuelve la abstención sin fuentes y no llama al redactor.
- Si hay información parcial, conserva lo disponible y señala lo que falta.
- Si hay respaldo, pasa al redactor solo los fragmentos aprobados, con sus números originales. Una cita fuera de ese conjunto se rechaza como error del contrato.

La revisión sigue usando un modelo y puede equivocarse. No la considero una garantía de que toda respuesta científica sea correcta. También mantuve la diferencia entre una no detección escrita en la fuente y un dato que simplemente no aparece.

## Activación y vuelta atrás

Dejé RAG_VERIFICAR_EVIDENCIA=1 en la entrega. Con 0 puedo volver al recorrido anterior al recrear la API. No hace falta borrar documentos ni recalcular sus embeddings.

La revisión usa MODEL_NAME; la redacción mantiene MODEL_RESPUESTA. Cuando encuentra respaldo añade una solicitud al proveedor. Si no lo encuentra, evita la llamada de redacción. Los conteos y esquemas que resuelvo localmente no pasan por esta etapa.

Los fallos de conexión o formato se informan como errores técnicos. No los trato como ausencia de información ni cambio de modelo sin indicarlo.

## Qué probé

Preparé las pruebas de tests/parciales/test_revision_evidencia.py sin red, Docker ni clave. Cubren un dato presente, otro ausente, una pregunta parcialmente respondible, una negativa documentada, referencias inválidas, cambios en la pregunta, errores del proveedor y la opción desactivada.

También retiré en una copia el control del rango de referencias para comprobar que las pruebas detectaran ese defecto. Lo detectaron.

Después definí ocho pruebas con contexto fijo antes de consultar al proveedor. Las ocho pasaron:

- Tres repeticiones de la hora ausente: se abstuvo sin fuentes y sin llamar al redactor.
- El filtro presente y la pregunta compuesta de intervalo y filtro.
- Un sensor con temperatura conocida y voltaje ausente.
- Una no detección escrita en la fuente.
- Dos filas de la tabla científica, una con el error de medida ausente.

Guardé [el plan](evaluaciones/revision_evidencia_20261207/plan.json) y [los resultados](evaluaciones/revision_evidencia_20261207/resultados.json). Las trazas quedaron en el respaldo local _respaldo_pre_revision_evidencia_20261207T213003Z.

Estas pruebas sirven para revisar el componente con un contexto conocido. Después comprobé también el recorrido HTTP; no las tomé como una evaluación completa de la recuperación científica.

## Preparación y cierre

La primera batería dio 359 pruebas aprobadas y tres omitidas. Al añadir las comprobaciones del generador, la batería del cierre quedó en 363 aprobadas y tres omitidas.

La imagen asistente-investigacion/api:0.8-b41 pasó 6/6. La revisión de entrega dio 7/7 y la de secretos, 5/5 en cada imagen. Antes de generar el registro confirmé la bitácora y conservé [la ejecución de preparación](evaluaciones/revision_evidencia_20261207/ejecucion_previa.json), que dio dos corridas de 14/14.

Al generar el cierre, un primer intento con cinco segundos de pausa recibió un 429 del proveedor. Lo guardé en [su medición](evidencia_b41/revision_evidencia_429_20261207.md). La repetición con veinte segundos dio 14/14 en ambas corridas, ejecución 5/5 y registro 6/6. E-13 se abstuvo sin fuentes en las dos.

El generador comprobó que la opción estuviera activa en el contenedor y la incluyó en la tabla de componentes. Dejé los resultados y los límites en [el registro](registro_ejecucion.md). Después incorporé [la lectura de mi colega](lectura_companero_b41_20261209.md) y aclaré los puntos que señaló, sin repetir ni cambiar las pruebas de esa ejecución.
