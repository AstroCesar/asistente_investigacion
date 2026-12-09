# Revisión local del Bloque 41

**Antecedente del cierre anterior:** el texto que sigue corresponde al código 50dc619 y sus 201 pruebas aprobadas. Se conserva sin trasladar sus cifras a la versión actual. El estado vigente está en [el control del Bloque 41](control_bloque41.md), [su registro](registro_ejecucion.md) y [la lectura del colega recibida el 9 de diciembre](lectura_companero_b41_20261209.md).

Estado: **comprobaciones técnicas completas en esta copia**. La lectura del nuevo registro por otra persona y la promoción al proyecto principal quedan pendientes. No se publicó nada.

## Qué se comprobó

| Requisito | Resultado real | Evidencia |
|---|---|---|
| Recorrido completo y repetible | 14/14 en cada una de dos corridas; EJE 5/5 | `docs/evidencia_b41/medicion_cierre.md` |
| Código fijado antes de medir | Commit local `50dc619`, sin cambios al comenzar | `docs/registro_ejecucion.md`, REG-3 |
| Registro generado | Fecha, código, imágenes, componentes y cifras medidos por el script | Zona AUTO del registro |
| Notas manuales actuales | Tres secciones completadas; la zona automática se conservó intacta | Debajo de AUTO:FIN |
| Verificador del registro | REG 6/6 | Comprobación local tras escribir las notas |
| Casos negativos del registro | Pruebas sobre repositorios temporales: plantilla sin completar, código cambiado incluso con commit, cifras alteradas, estado sin confirmar y texto con forma de secreto | `tests/test_verificar_registro.py` |
| Pruebas locales | 201 aprobadas, 3 omitidas; ninguna fallida | Medición del generador |
| Dockerfiles | 7/7 en cada servicio | Verificación previa al registro |
| Secretos | 5/5 para cada imagen y archivos de la copia | Control previo al commit local |
| Control de entrega anterior | ENT 7/7 | Su verificación cruzada corresponde al despliegue anterior; no acredita la lectura del nuevo registro |
| Persistencia | Ambos documentos conservaron ID, fuente y fragmentos tras reiniciar la API | `docs/evidencia_b41/persistencia_cierre.md` |
| Original conservado | 207 archivos coinciden con el respaldo previo | `docs/evidencia_b41/integridad_original.md` |
| Código de la imagen | Los 10 archivos del servicio coinciden con esta copia | `docs/evidencia_b41/imagen_y_codigo.md` |

## Cambios incorporados en esta copia

1. **RAG dentro de la composición.** La imagen instala las dependencias de Google y Chroma y usa un volumen persistente. El catálogo `ensayo-b41` contiene las dos notas del curso. Los papers se conservan aparte, en `datos/catalogo_ejemplo/`; no se mezclaron con este ensayo.
2. **Selección de fuentes.** El diagnóstico de la pregunta compuesta mostró que el plan del modelo proponía únicamente `plan_transito.txt` como fuente exclusiva. La persona no había excluido la tabla que contiene el filtro. Se corrigió `servicio/recuperacion.py`: sin menciones del usuario que delimiten documentos o años, la propuesta del modelo no reduce el catálogo. Las menciones explícitas conservan su selección. Esto no reúne catálogos separados.
3. **Pruebas de esa corrección.** Dos pruebas nuevas comprueban una restricción equivocada del plan y una pregunta de dos partes con otros nombres y valores. No se añadieron respuestas especiales para A2 ni para diez minutos.
4. **Generador del registro.** Reconoce el modo real, declara la carga persistente y distingue datos simulados de componentes reales. Las notas iniciales quedan por completar hasta que se escriben para la ejecución concreta. Las pruebas aisladas no reciben la clave ni el modo real del proceso que registra.
5. **Medición compartida.** El verificador hace dos corridas HTTP independientes. La primera alimenta también la tabla del registro; la segunda comprueba los criterios y fuentes de nuevo. Esto evita ejecutar una misma batería por cuatro caminos. No hay caché de respuestas ni se exige prosa idéntica a un modelo real.
6. **Pausa explícita.** Se puede espaciar cada escenario entre 0 y 30 segundos. Esta medición usó cinco. La pausa no cuenta como latencia HTTP ni convierte un rechazo en una respuesta aprobada.
7. **Documentación.** El README de esta copia describe el modo real, las direcciones y la configuración. Se conservaron el README y los registros anteriores en `docs/historico/`. La guía explica cómo preparar, cargar, comprobar y volver a abrir un catálogo. Se corrigió el comentario del ejemplo de configuración: el modo real sin clave declara un error, mientras que el simulado puede arrancar sin ella.
8. **Respaldo y separación.** Se trabajó en un repositorio local propio sin remoto. El original y el laboratorio científico se conservaron. Además del respaldo del código, se archivó el volumen del ensayo con la API detenida para evitar copiarlo mientras escribía.

## Mediciones que se conservaron

La primera corrida real dio 10/14 y la segunda 12/14. Sus archivos completos siguen en `docs/evidencia_b41/`. La aclaración sobre notas simuladas y la pausa se probaron juntas; no se atribuye su efecto únicamente al prompt.

El diagnóstico posterior localizó la selección incompleta de fuentes. Cambiando esa selección, la tercera corrida dio 14/14. Después se fijó el código y el generador hizo otras dos corridas independientes: ambas dieron 14/14 y el verificador 5/5. La bitácora conserva la preparación anterior al commit; el registro describe la medición posterior.

Los errores de cuota de una corrida previa se conservaron como disponibilidad del proveedor. En las dos corridas finales no hubo respuestas HTTP 503. Sus resultados completos permiten revisar las respuestas y las fuentes, además de las cifras.

## Límites y siguiente revisión

La corrida de cierre usa datos inventados del curso y componentes RAG reales. No hubo respaldo activo. Las tres pruebas omitidas son contratos de modo real que no reciben la clave en la batería aislada; el recorrido HTTP sí consultó al proveedor.

Falta que otra persona lea este registro sin ayuda e identifique qué fue real, qué fue simulado y qué no se comprobó. No se registra como realizada esa lectura ni se reemplaza por la verificación anterior del Bloque 38.

El cambio de selección puede afectar las preguntas científicas, por lo que corresponde repetir la evaluación de los tres papers y la tabla antes de promover esta revisión al trabajo principal. Los resultados anteriores no se presentan como una medición de esta versión. Las estadísticas nuevas sobre tablas, el historial de conversación y el selector visual de catálogos siguen fuera de este cierre.

No se hizo push, no se configuró un remoto y no se considera presentada una actividad. El siguiente bloque del curso es el 42, con casos válidos, inválidos y de borde.
