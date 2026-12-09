# Lectura de un colega del registro del Bloque 41

Revisor: colega de trabajo del autor.

Fecha y hora declaradas en la constancia recibida: 2026-12-09, 15:00 HSP (UTC-03:00).

Documento leído: registro_ejecucion.md de la versión incorporada en c530004, con código medido 51d8329.

El autor aportó la constancia reproducida abajo. Corresponde a una lectura del registro: no se le atribuye al colega una nueva ejecución de los verificadores, de Docker o de las pruebas. La revisión anterior del Bloque 38 es un antecedente distinto.

## Constancia recibida

> Constancia de lectura
>
> - Documento: `registro_ejecucion.md` — Bloque 41, código `51d8329`
> - Lectura: 2026-12-09, 15:00 HSP (UTC-03:00)
>
> 1. Componentes ejecutados realmente: interfaz y API (contenedores de la imagen `asistente-investigacion/api:0.8-b41` + sha256), carga de TXT/Markdown a índice persistente, recuperación con Chroma (léxica + identificadores + embeddings), revisión de evidencia con Gemini y modo de consulta con Gemini sobre el catálogo persistente. Resultado reportado: 14/14 escenarios, 363 pruebas aprobadas / 0 fallas / 3 omitidas, verificador 5/5.
>
> 2. Datos simulados y respaldo: simulados únicamente `plan_transito.txt` y `registro_sesion.md` (notas de ensayo, no papers científicos). No se usó ningún componente de respaldo.
>
> 3. Sin probar: validación sobre los tres papers y la tabla (las 8 sondas de contexto fijo no la sustituyen); los tres contratos reales sin clave en la batería aislada (las 3 omitidas), aunque las consultas HTTP sí usaron el proveedor real; operaciones sobre columnas completas; atención simultánea de varios usuarios; el selector de modelos (otra copia, no participó); capacidad bajo carga (el espaciado de 20 s no la demuestra).
>
> 4. Confuso o contradictorio:
>
> - 7 iteraciones, 6 conservadas: no se explica el destino de la séptima.
> - "Las dos corridas 14/14" vs. el intento con pausa de 5 s que dio 13/14 y 14/14 (429 en E-05): no se aclara cuál corrida queda certificada.
> - Campo "Imágenes": etiqueta y digest sha256 marcados ambos "(healthy)", sin distinguir si son una o dos instancias.
> - Gemini como componente "real" frente a "3 omitidas por falta de clave": se aclara solo en prosa, la tabla de Componentes no lo distingue.
> - Alcance: `51d8329` cubre un subconjunto; el selector de modelos queda fuera.
> - "14/14 cumplidos" se lee como validación funcional y científica a la vez; solo sostiene lo primero.

## Aclaraciones incorporadas

Las observaciones se conservaron y se atendieron en las notas manuales del [registro](registro_ejecucion.md). Se mantuvieron intactos el código, el README, los escenarios, la bitácora, las mediciones y la zona automática.

| Observación | Aclaración y decisión | Evidencia |
|---|---|---|
| Siete iteraciones y seis conservadas | Se descartó la iteración 3; la 7 sí se conservó. La regla descartada trataba cualquier pregunta sobre A2 como una pregunta sobre su filtro y hacía fallar el control de la hora ausente. Se explica el recuento sin cambiar la tabla original. | Fila 3 de la [bitácora](bitacora_ajustes.md). |
| Dos resultados de corridas distintos | El cierre corresponde a las dos corridas finales con veinte segundos de pausa: 14/14 y 14/14. El intento anterior con cinco segundos dio 13/14 y 14/14 y no se cuenta como aprobado. | [Medición final](evidencia_b41/medicion_cierre.md) e [intento anterior](evidencia_b41/revision_evidencia_429_20261207.md). |
| Imágenes y estado healthy ambiguos | Son dos contenedores: la primera entrada identifica la imagen de la API; el identificador sha256 de la segunda corresponde a la interfaz. Healthy era el estado de cada contenedor en aquella ejecución, no una propiedad de una imagen sin ejecutar. | El generador ordena la salida por api e interfaz en registrar_ejecucion.py; las notas manuales ahora identifican ambas entradas. |
| Gemini real frente a tres pruebas omitidas | La tabla de componentes describe la ruta HTTP registrada. La batería aislada se ejecutó con la clave vacía: pasó 363 pruebas y omitió los tres contratos que requieren proveedor real. Las dos corridas HTTP sí usaron Gemini. Se explicitan los dos ámbitos. | Función pruebas() de registrar_ejecucion.py y cifras originales del registro. |
| Selector fuera del alcance | La exclusión es correcta y se conserva. El selector está en otra copia y no intervino en el cierre; no se añade para atender una observación documental. | Sección Qué no se probó del registro. |
| 14/14 puede parecer una validación científica | La cifra corresponde a los criterios de catorce escenarios funcionales sobre dos notas simuladas. No acredita toda la funcionalidad del producto ni la corrección científica del catálogo de papers. | Escenarios originales y límites del registro. |

De las seis filas conservadas de la bitácora, cinco mejoran con el mismo denominador. La iteración 2 añade controles y pasa de doce a catorce escenarios; se conserva, pero no se cuenta como una mejora con el mismo conjunto. Esto explica también por qué el generador informa seis conservadas y el verificador de ejecución informa cinco mejoras.

## Resultado de esta lectura

La constancia identifica los componentes reales, los datos simulados, la ausencia de respaldo y los límites de lo probado. Sus seis observaciones de claridad quedaron registradas y dieron lugar a aclaraciones documentales. No se sustituyeron por una aprobación genérica ni se cambiaron las expectativas de las pruebas.

No consta una segunda lectura del colega después de estas aclaraciones. No se le atribuye aprobación de un texto que no ha comunicado haber leído.

La vigencia del registro se comprueba con verificar_registro.py después de incorporar estas notas. Los resultados de ejecución siguen perteneciendo al ensayo del 7 de diciembre; esta lectura no es una nueva corrida ni una evaluación científica.
