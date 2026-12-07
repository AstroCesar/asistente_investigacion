# Cómo preparar archivos para el catálogo RAG

Esta guía corresponde al modo real integrado en esta revisión local. Para organizar la carga y comprobar un catálogo nuevo, sigue [el procedimiento de catálogos](procedimiento_catalogos.md). La guía anterior de la API de práctica se conserva en [el histórico](historico/guia_preparacion_fuentes_api_practica.md).

## Archivos y carpetas

Prepara un TXT o Markdown por artículo y otro archivo para cada tabla con identidad propia. Guarda el texto revisado en UTF-8, conservando títulos, secciones, cifras, signos, incertidumbres y unidades. La app no convierte PDF: esa preparación se realiza fuera del prototipo.

Puedes organizar tu copia así:

```text
mi_estudio/
  papers/
    autor_2025_objeto.md
    otro_autor_2024_objeto.md
  tablas/
    mediciones_del_estudio.md
```

Las carpetas organizan tu equipo. La API recibe archivos de a uno y conserva su nombre, no la ruta de carpetas. El catálogo activo es lo que separa un estudio de otro.

Usa nombres distintos dentro del catálogo. Dos archivos llamados `resultados.md`, aunque estén en carpetas diferentes, llegan con el mismo nombre. La carga posterior con ese nombre sustituye la versión activa del anterior. Si quieres conservar dos versiones como fuentes diferentes, usa nombres distintos y deja la versión clara en su contenido; la búsqueda podrá encontrar ambas. El inventario de artículos agrupa documentos con el mismo DOI como una misma obra.

## Cabecera de los artículos

La carga acepta texto sin una plantilla bibliográfica, pero para consultar autores, años o cantidad de artículos conviene empezar el Markdown con esta cabecera. Es un ejemplo de estructura, no un artículo ni una medición reales:

```markdown
---
title: "Título original del artículo"
authors: ["Nombre completo del primer autor", "Nombre completo del segundo autor"]
year: 2025
doi: "DOI real, si existe"
source_url: "Enlace al original, si existe"
---

# Título original del artículo

## Abstract

Resumen original revisado.

## Resultados

Texto y tablas revisados de la fuente.
```

Sustituye los ejemplos por sus datos reales. Omite `doi` si el documento no tiene uno; no uses el texto de ejemplo como valor.

El lector bibliográfico actual reconoce `title`, `authors`, `year` y `doi`, escritos en una línea cada uno. `authors` debe contener una lista completa de nombres entre corchetes y comillas. No uses «et al.» como si fuera la lista completa para contar autores. El enlace de origen queda como referencia de la persona que revisa.

La cabecera debe quedar completa dentro del primer fragmento, que hoy tiene 1.600 caracteres. Una lista de autores muy extensa requiere revisar esta limitación antes de esperar conteos correctos; no recortes nombres para hacerla caber. La lectura de cabeceras largas o con listas en varias líneas todavía necesita ampliarse.

El prototipo identifica los artículos del inventario por la presencia de DOI. Un paper sin ese campo puede quedar clasificado como documento general. El archivo sigue siendo consultable como texto, pero la pregunta «cuántos artículos hay» requiere comprobar esta clasificación.

## Preparar una tabla

Incluye un título o leyenda que identifique la muestra, el origen, la versión y la selección de objetos. Separa las tablas con texto o encabezados propios. Dos tablas distintas con las mismas columnas no deben quedar separadas solamente por líneas vacías: el fragmentador actual puede reunirlas como si fueran una sola.

Ejemplo de estructura:

```markdown
---
title: "Mediciones de la muestra A"
data_rows: 2
columns: 5
---

# Mediciones de la muestra A

Origen y versión: completar con la fuente real.
Muestra: explicar qué objetos se incluyen y cuáles se excluyen.

## Tabla 1. Metalicidades de la muestra A

| Objeto | [Fe/H] [dex] | Error [dex] | Método | Referencia |
|---|---|---|---|---|
| Objeto A | valor original | error original | método original | fuente |
| Objeto B | valor original | | método original | fuente |

La celda de error del objeto B está vacía porque la fuente no informa ese dato.
```

Este ejemplo tampoco contiene mediciones reales. `data_rows` cuenta filas de datos, sin el encabezado; `columns` cuenta columnas. Esos campos ayudan a describir el archivo, pero la app no comprueba automáticamente que coincidan con la tabla.

Conserva los identificadores de los objetos, las unidades y las definiciones de cada error. Usa nombres que distingan campos parecidos, o añade una leyenda verificada que los explique. Por ejemplo, varios campos llamados `Delta_R` necesitan indicar a qué distancia o radio acompañan y qué representan. No atribuyas un nivel de confianza que la fuente no declare.

Una celda vacía representa un dato ausente, salvo que la fuente indique otra convención. Déjala vacía o conserva su marcador y explica la convención; no la conviertas en cero. El número de miembros de una subpoblación tampoco equivale necesariamente al tamaño total de la muestra.

Si repartes los datos de los mismos objetos en varias secciones, mantén un identificador estable. El agrupador actual reconoce específicamente `Cluster Name` como primera columna y reúne por ese nombre las distintas secciones. Otras cabeceras se indexan por filas y necesitan comprobarse antes de esperar el mismo cruce. Si adaptas nombres de columnas, registra su correspondencia con los originales.

## Tamaños y límites comprobados

El catálogo de ejemplo contiene tres papers y una tabla de 188 objetos y 45 columnas, organizada en nueve secciones. Se probó la consulta de varios datos de ese conjunto. Esto no establece un máximo admitido para otras tablas ni garantiza consultas completas sobre todas sus filas.

El endpoint no impone hoy un límite de filas, columnas o tamaño de archivo. Que acepte un Markdown grande no demuestra que pueda interpretarlo y consultarlo bien. Para preparar un catálogo nuevo, empieza con pocos artículos y una tabla que puedas revisar; amplía el tamaño después de medir sus resultados.

Las tablas completas recuperadas tienen un presupuesto de contexto de 24.000 caracteres por tabla. Cuando se supera, el contexto marca la selección como parcial. Los cálculos estadísticos y la consulta estructurada de tablas grandes quedan para otra etapa.

## Qué comprobar al cargar

La validación de entrada actual comprueba extensión TXT/Markdown, codificación UTF-8 y contenido no vacío. No obliga a incluir una cabecera bibliográfica completa ni garantiza unidades o muestra bien descritas: esas partes requieren la preparación y revisión de la persona.

Como evolución futura se propone revisar el contenido con IA antes de incorporarlo: señalar metadatos ausentes, tablas ambiguas o problemas de estructura y devolver observaciones. Ese paso no está implementado en esta entrega y no debe confundirse con la revisión mecánica local que ya se realiza durante la carga.

En el laboratorio real, la respuesta de carga debe indicar `estado: indexado` y un número positivo de fragmentos. Los archivos persisten en el índice mientras se conserve el almacenamiento del catálogo.

Los modos simulado y de respaldo siguen siendo rutas de práctica. Si ves `estado: en_memoria` o `fragmentos_indexados: 0`, comprueba qué modo está activo antes de usar esta guía como evidencia de una indexación real.

Por último, realiza las comprobaciones del [procedimiento](procedimiento_catalogos.md) y guarda [su registro](plantillas/registro_catalogo.md). Preparar bien los archivos facilita la búsqueda; revisar sus respuestas permite detectar las limitaciones que todavía tenga ese catálogo.

## Bibliografía y estructura del documento

La revisión estructurada conserva los encabezados Markdown, las tablas y las entradas bibliográficas. Para que el conteo sea identificable, la bibliografía debe estar en una sección como `## References`, `## Bibliografía` o `## Referencias bibliográficas`, con una viñeta o número por entrada. Una entrada puede continuar en varias líneas. Las líneas de una misma referencia no se cuentan como referencias diferentes.

El conteo corresponde a las entradas presentes en el Markdown, no a las menciones de citas en el cuerpo ni a una comprobación independiente del PDF original. Se conservan las entradas repetidas del archivo; no se presentan como obras únicas. Una bibliografía ausente, declarada incompleta o sin delimitación reconocible queda pendiente de revisión y no recibe un total de cero.

El archivo se puede cargar aunque su bibliografía no tenga ese formato. Su texto sigue disponible para recuperación; la app informa que no dispone de un conteo estructurado fiable. La sección siguiente a la bibliografía, como un apéndice, se conserva separada.
