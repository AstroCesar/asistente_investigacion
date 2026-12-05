# Cómo incorporar y comprobar un catálogo nuevo

Procedimiento de la versión RAG integrada, actualizado el 4 de diciembre de 2026.

Un catálogo reúne las fuentes de un estudio. Se prepara y comprueba cuando se incorpora o cambia material. Una persona que consulta el mismo catálogo ya revisado no necesita volver a cargarlo ni repetir todas sus pruebas.

La app actual tiene un catálogo activo por instancia. Su nombre se elige al arrancar el servicio; no hay cuentas de usuario ni selector de catálogos en pantalla. Cambiar el catálogo activo cambia lo que consulta toda esa instancia. Las colecciones persistidas permiten conservar estudios separados, pero no equivalen a un sistema de permisos por usuario.

## 1. Preparar las fuentes

Sigue primero [Cómo preparar los archivos](guia_preparacion_fuentes.md).

- Un archivo por artículo y otro para cada tabla que necesite conservar su identidad.
- TXT o Markdown revisados, en UTF-8. La app no extrae ni convierte PDF.
- Nombres distintos dentro del catálogo, aunque los originales estén en carpetas diferentes.
- Título, autores, año y DOI reales, cuando existan, en la cabecera que describe la guía.
- Tablas con leyenda, muestra, columnas, unidades y significado de los valores ausentes. Cada tabla debe tener un encabezado o texto que la distinga de la siguiente.

Antes de cargar, anota qué archivos esperas encontrar, qué versión usas y qué fuentes deben permanecer separadas. Si hay definiciones ambiguas, como varios campos llamados `Delta_R`, acláralas con el responsable de los datos antes de atribuirles un significado.

## 2. Elegir el catálogo

Quien inicia el laboratorio asigna un identificador, por ejemplo `cumulos-ensayo`. Debe tener entre 3 y 61 caracteres: letras minúsculas, números, guion o guion bajo; comienza por letra o número.

Para un estudio independiente, usa otro identificador. Si solo agregas un artículo al mismo estudio, puedes conservar el catálogo. Para retirar archivos, la versión actual no tiene una operación de borrado en la interfaz: prepara otro catálogo con las fuentes que sí deban quedar, conservando el anterior como respaldo.

Desde la raíz del repositorio, configura `RAG_CATALOGO` en tu archivo local `.env` con el identificador elegido y selecciona `MODELO` real. Conserva la clave del proveedor en esa configuración local. Después aplica la configuración:

```powershell
docker compose up -d --build --wait --wait-timeout 90
```

El ejemplo de nombre no se aplicó al escribir esta guía. Cambiar el catálogo requiere recrear el servicio con esa configuración; no basta reiniciar el proceso existente. Las instrucciones de entorno están en el README.

Para volver a abrir un catálogo guardado, arranca con su mismo identificador. No hace falta reenviar los documentos ni volver a calcular sus embeddings por cerrar la app o apagar el PC. El volumen de Docker debe conservarse; `docker compose down -v` lo eliminaría.

## 3. Comprobar dónde se va a cargar

Abre http://127.0.0.1:8092/salud. Debe indicar:

- `modelo_activo: real`.
- El identificador del catálogo que acabas de elegir.
- `estado: ok`.

La salud confirma el estado local, pero no prueba que el proveedor tenga cuota ni que todas las consultas se resuelvan. La API de práctica del proyecto original puede usar otros puertos; los de este procedimiento son 8092 para la API y 8093 para la interfaz.

## 4. Cargar y registrar los archivos

En http://127.0.0.1:8092/docs, abre `POST /documentos`, pulsa `Try it out`, elige un archivo y pulsa `Execute`. Repite de a uno. La interfaz de preguntas todavía no incluye un cargador de carpetas o archivos.

También puedes usar PowerShell, sustituyendo la ruta del ejemplo:

```powershell
curl.exe -F "archivo=@D:/Mis_estudios/cumulos/papers/articulo.md" http://127.0.0.1:8092/documentos
```

En modo real, la carga completa devuelve HTTP 201, `estado: indexado`, su `documento_id`, el nombre en `fuente` y un número positivo de `fragmentos_indexados`. Registra esos datos. Cada fragmento es un pasaje: 200 fragmentos no significan 200 papers.

Comprueba que la fuente recibida sea la correcta. Puedes consultar sus datos con `GET /documentos/{documento_id}`, usando el ID real de la respuesta. Los ID y fragmentos indexados no demuestran por sí solos que se recuperó bien una tabla o se interpretó correctamente un resultado.

Si una carga falla, no la marques como completada. Conserva el error y comprueba el registro antes de reintentarlo. El índice publica la nueva versión después de guardar todos sus fragmentos. Los reintentos pueden consumir cuota; no conviene repetir una carga a ciegas.

## 5. Revisión local estándar

Cada carga en modo real prepara automáticamente `revision_recuperacion`, ligada a la versión del documento. La respuesta de `POST /documentos` y la consulta `GET /documentos/{documento_id}` muestran su resumen.

Este control revisa el mapa de fragmentos y apartados, la forma de las tablas y hasta tres sondas de acceso léxico derivadas del propio texto. Las siglas se aprovechan cuando el documento las define expresamente y no tienen sentidos incompatibles. No se necesita preparar preguntas especiales para cada paper.

- `sin_incidencias_mecanicas`: esos controles locales no encontraron problemas.
- `revisar`: lee `incidencias` para saber qué apartado, mapa o tabla requiere atención. No se bloquea automáticamente la consulta del catálogo.
- `sondas_localizadas` y `sondas_ejecutadas`: indican cuántas comprobaciones de acceso local se pudieron resolver.
- `llamadas_al_proveedor: 0`: este control no llama al modelo ni calcula embeddings. La carga normal sí puede necesitar embeddings nuevos.

Para repetirlo sobre el catálogo activo, desde la raíz de esta copia:

```powershell
docker compose exec -T api python -m servicio.revision_recuperacion
```

El comando imprime un informe JSON y devuelve 0 cuando hay documentos y no encuentra incidencias mecánicas; devuelve 1 si hay algo que revisar o el catálogo está vacío. Usa los datos y el modelo de embeddings registrados en el índice, sin necesitar una clave del proveedor. Puede consultar otro catálogo con `--catalogo nombre`.

Las tres sondas se construyen a partir de títulos y palabras del documento. Comprueban acceso léxico a partes del material; no son preguntas científicas independientes ni una evaluación de los embeddings. Una revisión mecánica correcta no certifica la interpretación de las respuestas.

## 5.1 Revisión científica breve cuando haga falta

Prepara las expectativas leyendo las fuentes antes de preguntar a la app. Estas cinco categorías sirven como referencia. Elige una muestra pequeña según lo que cambió; no se ejecuta automáticamente este cuestionario con cada archivo:

| Comprobación | Qué revisar |
|---|---|
| Inventario y alcance | Identifica los documentos esperados y su tema; no mezcla otro catálogo ni confunde papers con fragmentos. |
| Dato puntual | Recupera un resultado conocido con signo, valor, incertidumbre, unidad y fuente. |
| Pregunta amplia | Recupera una explicación o conclusión relevante, con el alcance y las cautelas del estudio. |
| Tabla, lista o cruce entre fuentes | Usa la muestra y columnas correctas, respeta las fuentes solicitadas y no presenta una parte como el conjunto completo. |
| Información ausente | Reconoce lo que falta; no rellena celdas vacías, inventa cifras ni importa datos de una fuente que se excluyó. |

Si el catálogo contiene varios trabajos o tablas distintos, amplía la muestra para que ninguno quede sin comprobar. La muestra manual sirve para revisar el uso científico del material, no como certificación ni garantía estadística.

Revisa la respuesta y sus extractos. Tener una cita válida no prueba que cada afirmación esté respaldada. Distingue un resultado del estudio de un antecedente bibliográfico, una interpretación de una certeza y un sesgo de medida de una diferencia física real.

Si falta un resultado esencial o se mezclan muestras, registra el catálogo como **pendiente de revisión** y localiza el fallo antes de basar conclusiones en él. No cambies las expectativas para hacer pasar la respuesta.

## 6. Comprobar la persistencia

Guarda primero los ID de los documentos y una pregunta que haya funcionado. Después de reiniciar la app con el mismo catálogo, consulta al menos uno de esos ID y repite esa pregunta.

El resultado debe conservar el dato y su fuente; la frase puede variar. Quien administra la app puede reiniciar la API desde la raíz del proyecto:

```powershell
docker compose restart api
docker compose ps
```

`restart` reinicia el contenedor existente: no cambia su catálogo. Para seleccionar otro hay que cambiar la configuración y aplicar `docker compose up -d`. Espera a que los servicios estén sanos antes de repetir la comprobación.

## 7. Dejar el registro

Copia [la plantilla de registro](plantillas/registro_catalogo.md) a una carpeta propia del catálogo, por ejemplo `docs/catalogos/cumulos-ensayo/registro_2026-12-04.md`. Rellena solo lo que hayas ejecutado. No guardes claves ni valores secretos.

El registro debe permitir reconstruir qué archivos se cargaron, qué versión del sistema se usó, qué se preguntó, qué respondió y qué quedó pendiente. La plantilla no genera evidencia ni significa que la revisión ya esté hecha.

## Cuándo repetir cada revisión

La búsqueda separa las necesidades de evidencia de las preguntas compuestas y puede completar los casos con pasajes de la misma fuente. Es un mecanismo compartido por los catálogos. La [revisión del 5 de diciembre](cobertura_recuperacion_20261205.md) documenta una mejora controlada y una respuesta normal que sigue parcial; no debe tomarse como una validación científica automática de nuevas cargas.

| Cambio | Revisión necesaria |
|---|---|
| Otra persona usa el mismo catálogo, sin cambios | Comprobar que abrió el catálogo correcto; no repetir indexación ni todo el cuestionario. |
| Se añade o sustituye un documento | Revisión local automática de esa versión; añadir una consulta conocida o un cruce si se necesita comprobar su uso científico. |
| Se incorpora un estudio independiente | Preparar otro catálogo; usar la revisión local y comprobar una muestra breve y su persistencia. |
| Se cambia cómo se fragmenta, recupera o genera la respuesta | Ejecutar las pruebas del componente y los casos afectados. Reservar una evaluación amplia para una versión importante o un cambio de alcance. |
| Se cambia el modelo de embeddings o su dimensión | Preparar un índice compatible nuevo; no mezclar vectores distintos. Conservar el anterior y volver a validar. |

`evaluar_busqueda20.py` y las preguntas de reserva actuales evalúan nuestro catálogo de cúmulos. Sus expectativas no sirven automáticamente para otro conjunto de papers. Para un catálogo nuevo deben prepararse preguntas y fuentes esperadas de ese material.

Si aparece una cuota agotada, registra el problema de disponibilidad y espera a que se restablezca o revisa la configuración del proveedor. No lo clasifiques como falta de información científica del catálogo.

## Qué todavía requiere desarrollo

La preparación del material y su revisión científica siguen siendo manuales. El control mecánico de estructura y acceso local ya se ejecuta automáticamente con cada carga. Aún no hay registro automático de cada catálogo, asistente de carga con validación bibliográfica, pruebas generadas y verificadas automáticamente, gestión de usuarios o selector visual de colecciones. Los cálculos estadísticos sobre las tablas siguen fuera de esta etapa.

Más adelante conviene automatizar primero el inventario, la validación de formato y el registro de cargas. La revisión del significado científico de una respuesta seguirá necesitando fuentes y criterio del investigador.
