# Registro de ejecución

<!-- AUTO:INICIO -->
## Ejecución

| Campo | Valor |
|---|---|
| Fecha (UTC) | 2026-12-03 20:31:30 |
| Commit del código | 7fde8c7 (con cambios sin confirmar) |
| Python local (verificador) | 3.14.7 |
| Imágenes | asistente-investigacion/api:0.4 (healthy), asistente-investigacion/interfaz:0.1 (healthy) |
| Comando de escenarios | `python ejecutar_escenarios.py --destino interfaz` |

## Componentes

| Componente | Modo | Detalle |
|---|---|---|
| Interfaz | real | contenedor asistente-investigacion/interfaz:0.1 |
| API | real | contenedor asistente-investigacion/api:0.4 |
| Carga de documentos | real | TXT y Markdown quedan en memoria mientras corre la API |
| Datos de prueba | simulado | plan_transito.txt y registro_sesion.md |
| Modo de consulta | respaldo | las mismas reglas de práctica, activadas con permiso explícito |

## Resultados

- Escenarios: 11 de 14 cumplidos por la interfaz.
- Pruebas automáticas: 143 pasan, 0 fallan, 3 omitidas.
- Verificador de ejecución: 4 de 5 comprobaciones cumplidas.
- Ajustes: 3 iteraciones, 2 conservadas (ver docs/bitacora_ajustes.md).

| Escenario | Categoría | Resultado |
|---|---|---|
| E-01 | frecuente | pasa |
| E-02 | frecuente | pasa |
| E-03 | variante | pasa |
| E-04 | variante | pasa |
| E-05 | variante | pasa |
| E-06 | variante | falta 'rojo' en respuesta; fuentes []; esperadas ['registro_sesion.md'] |
| E-07 | compuesta | falta '10 minutos' en respuesta; falta 'rojo' en respuesta; fuentes []; esperadas ['plan_transito.txt', 'registro_sesion.md'] |
| E-08 | fuera de alcance | pasa |
| E-09 | fuera de alcance | pasa |
| E-10 | sin mezcla | pasa |
| E-11 | error esperado | pasa |
| E-12 | error esperado | pasa |
| E-13 | control | pasa |
| E-14 | control | falta '10 minutos' en respuesta; fuentes []; esperadas ['plan_transito.txt'] |
<!-- AUTO:FIN -->

## Qué se observó

Esta corrida pidió el modelo real, que aún no está conectado a la API, y autorizó expresamente el respaldo. `/salud` declaró `respaldo` antes de ejecutar los escenarios. Las preguntas de práctica con la redacción prevista devolvieron el dato y la fuente; E-06, E-07 y E-14 mostraron que otras formas de preguntar siguen sin respuesta aunque las notas contienen los datos. El registro sigue siendo preliminar.

## Qué no se probó

El componente Modo de consulta atendió con respaldo mediante reglas. Los 11 escenarios cumplidos incluyen dos entradas inválidas rechazadas antes de consultar; no prueban el modelo real ni la búsqueda con Chroma. Las tres pruebas de contrato del cliente real quedaron omitidas. Tampoco se probó persistencia después de reiniciar, consultas simultáneas ni el catálogo personal de tres papers y una tabla; ese catálogo quedó fuera de la API y de la imagen.

## Siguiente paso

Probar con datos de ensayo la conexión entre carga, recuperación de pasajes y respuesta; repetir después los escenarios que hoy fallan sin cambiar sus expectativas.
