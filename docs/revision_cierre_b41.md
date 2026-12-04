# Revisión local del cierre del Bloque 41

Estado: en preparación. No equivale a una entrega aprobada.

Esta carpeta reúne una copia del proyecto y la integración del laboratorio RAG. El proyecto original y el laboratorio se conservaron. El repositorio de esta revisión se inició sin remoto: no se publicará con estos comandos.

## Cambios que se están comprobando

| Cambio | Motivo | Comprobación prevista |
|---|---|---|
| Dependencias de Chroma y Google en la imagen | El Dockerfile anterior solo instalaba la API de práctica | Construcción y arranque con modo real |
| Volumen persistente y catálogo de ensayo separado | Los escenarios no deben mezclarse con los papers | Salud, carga y fuentes de los 14 escenarios |
| Generador compatible con modo real | Antes rechazaba el modo y declaraba carga temporal | Pruebas unitarias y tabla de componentes medida |
| Notas manuales nuevas | Las anteriores describían otro código y otra ejecución | Relectura después de generar, fuera de AUTO |
| Bitácora conservada y ampliada con evidencia | No se debe presentar el resultado anterior como si perteneciera al RAG actual | Medición nueva con las expectativas originales |
| Código guardado antes de registrar | El hash debe identificar la versión realmente ejecutada | REG-3, sin ignorar cambios de código |

Los archivos científicos del catálogo de ejemplo se conservan en `datos/catalogo_ejemplo/`, fuera de la imagen. La corrida de cierre usará las notas de `docs/datos_prueba/`. La revisión científica de esos papers es evidencia adicional y no sustituye a los escenarios del curso.

No se cambiarán las expectativas de los escenarios ni se editará a mano su zona automática. Los resultados fallidos se conservarán si aparecen. Las revisiones de agentes son apoyo técnico; no se registrarán como una lectura de un compañero humano.

Quedan por ejecutar las comprobaciones, generar el registro y completar esta revisión con las cifras reales. La segunda lectura del registro por otra persona quedará pendiente hasta que exista esa lectura.

## Comprobaciones previas al registro

Los 199 tests locales pasaron y tres contratos de modo real quedaron omitidos porque las pruebas unitarias no reciben la clave. Los dos Dockerfiles dieron 7/7; el escaneo de archivos, Git e imágenes dio 5/5 por imagen. La comprobación de entrega anterior dio 6/7 durante la preparación: faltaba el archivo de medición que todavía debe generar el registro. No se creó una evidencia ficticia para hacer pasar ese control.

La primera corrida real del cierre dio 10/14. E-02 y E-06 se abstuvieron; E-07 y E-08 devolvieron 503 durante rechazos 429 del proveedor. Se conservó en `docs/evidencia_b41/primera_medicion_cierre.json`. El diagnóstico posterior encontró el filtro en el contexto y lo respondió correctamente, por lo que esa disponibilidad puntual no reemplaza la corrida fallida.

Se aclaró que una nota simulada permite contestar qué figura en ella y se agregó una pausa configurable entre escenarios. Los cambios se miden juntos: no se atribuirá una mejora exclusivamente al prompt sin un ensayo que lo aísle.

El verificador conserva dos corridas HTTP independientes y usa la primera también para comprobar los casos y generar la tabla. Esto evita repetirla por otros dos caminos. Las pruebas aisladas verifican que la segunda llamada sea independiente y que el generador rechace una medición ausente o incompatible con el resumen. No se utiliza caché de respuestas para probar repetibilidad.

## Hallazgo en la selección de fuentes

La segunda medición dio 12/14. El diagnóstico de la pregunta compuesta mostró que el plan del modelo proponía únicamente `plan_transito.txt` y marcaba la consulta como exclusiva. La persona no había excluido `registro_sesion.md`, que contiene el filtro. El generador recibió solo el intervalo y se abstuvo al faltar la otra parte. El diagnóstico se conserva en `docs/evidencia_b41/diagnostico_compuesta.jsonl`.

Se corrigió `servicio/recuperacion.py`: cuando la pregunta no menciona documentos o años que delimiten las fuentes, la propuesta del modelo no reduce el catálogo. Las menciones explícitas siguen usando su selección; los catálogos separados siguen aislados. Esto aumenta los candidatos de una consulta abierta y requiere repetir también la evaluación científica antes de atribuirle una mejora en papers.

Dos pruebas nuevas comprueban una restricción equivocada del plan y que una pregunta de dos partes reciba ambas fuentes, con datos distintos de los escenarios. La batería local dio 201 pruebas aprobadas y 3 omitidas. La tercera corrida HTTP dio 14/14. Se conserva completa en `docs/evidencia_b41/tercera_medicion_cierre.json`; falta comprobar dos corridas independientes al registrar el código fijado.
