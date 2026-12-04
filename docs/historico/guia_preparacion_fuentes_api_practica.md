# Cómo preparar archivos para el prototipo

Si tienes varios artículos para un estudio, guarda cada uno en un archivo distinto. Puedes ordenarlos en carpetas en tu equipo, pero al cargarlos el prototipo solo conserva el nombre del archivo. Así puedes volver al artículo que respalda una respuesta sin confundirlo con los demás.

## Qué archivos recibe hoy

La API acepta archivos `.txt` y `.md` de a uno. Deben estar guardados en UTF-8 y contener texto. Si el material original está en PDF, prepara y revisa el texto fuera de esta app antes de cargarlo. Aquí no convertimos PDF ni corregimos automáticamente lo que se haya extraído mal.

Por ahora el contenido queda en memoria y se pierde al reiniciar el servicio. La respuesta de carga indica `estado: en_memoria` y `fragmentos_indexados: 0`. Todavía no hay un índice de los archivos que sube la persona.

## Si tienes varios papers

Usa un `.md` o un `.txt` por artículo. Ponles nombres distintos, por ejemplo:

```text
estudio_transitos/
  papers/
    garcia_2024_fotometria.md
    lopez_2023_transitos.md
  notas/
    preguntas_del_estudio.md
```

Las carpetas sirven para organizar tu copia local. La API no recibe la carpeta como un proyecto ni la usa para separar materiales.

**Advertencia sobre nombres repetidos:** dos archivos llamados `resultados.md`, aunque estén en carpetas diferentes, llegan con el mismo nombre. En la versión actual el segundo reemplaza el texto del primero. Para evitarlo, usa un nombre distinto por archivo.

Mientras no haya una pantalla de carga, puedes enviar cada archivo desde PowerShell, con el servicio encendido. Desde la carpeta que contiene `estudio_transitos`, por ejemplo:

```powershell
curl.exe -F "archivo=@estudio_transitos/papers/garcia_2024_fotometria.md" http://127.0.0.1:8000/documentos
curl.exe -F "archivo=@estudio_transitos/papers/lopez_2023_transitos.md" http://127.0.0.1:8000/documentos
```

También conviene evitar un solo Markdown con varios papers pegados. La fuente que devuelve la API es el nombre del archivo; si cada artículo tiene el suyo, es más fácil comprobar de dónde salió un dato. Esta versión todavía no da números de página ni separa proyectos de distintos investigadores.

## Cómo escribir un Markdown

No hay una plantilla obligatoria para que la carga acepte el archivo. Para poder revisar su origen después, puedes empezar así:

```markdown
# Título original del artículo

Autores: nombres que figuran en el artículo
Año: año de publicación
Referencia o DOI: dato original, si existe
Origen: archivo original o enlace, si corresponde

## Resumen

Texto revisado del artículo.

## Resultados

Datos y unidades tal como aparecen en la fuente.
```

Esos datos ayudan a la persona que revisa el archivo. El servicio actual no interpreta de forma especial los campos `Autores`, `DOI` u `Origen`. Si anotas una página, comprueba antes que coincida con el original; la API todavía cita solo el nombre del archivo.

## Si también tienes una tabla de datos

Puedes cargar un paper y una tabla pequeña escrita en Markdown como archivos separados. La API recibe ambos, pero hoy solo reconoce las dos preguntas de práctica descritas abajo. No sabe cruzar los datos de la tabla con el paper ni hacer cálculos sobre filas arbitrarias.

Para las pruebas de este prototipo llamaré *tabla pequeña* a una tabla de hasta **50 filas de datos y 10 columnas**, guardada en su propio `.md`. Es un límite de alcance para preparar ejemplos que podamos revisar a mano. No es todavía una validación del programa: hoy el endpoint no cuenta filas ni columnas, y la única tabla consultada en las pruebas tiene dos filas.

Una tabla más grande no conviene convertirla a un Markdown enorme para esta versión. El servicio podría aceptar el archivo por su extensión, pero lo dejaría en memoria sin un sistema de consultas adecuado. Para una etapa posterior queda la carga de tablas grandes como datos estructurados, conservando columnas, unidades y valores faltantes, y relacionándolas con los papers del mismo proyecto. Antes de ofrecer esa carga habrá que definir y probar sus límites reales. Esa parte aún no está implementada.

## Qué respuestas puedes esperar ahora

Cargar un archivo devuelve HTTP 201 si pasa las comprobaciones de formato, pero eso todavía no significa que la API pueda responder cualquier pregunta sobre él. La lógica actual reconoce solo dos preguntas de práctica y los datos escritos como en `docs/datos_prueba/plan_transito.txt` y `docs/datos_prueba/registro_sesion.md`. Ante otras preguntas dice que no tiene información suficiente y deja `fuentes` vacía.

Cuando conectemos la indexación y la recuperación de los archivos cargados, revisaremos esta guía con pruebas sobre varios artículos. Hasta entonces sirve para preparar archivos legibles y mantener clara la procedencia de cada uno, sin presentar la API de práctica como un lector general de papers.
