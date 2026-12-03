# Verificación cruzada del despliegue

Revisor: colega de trabajo del autor
Repositorio revisado: AstroCesar/asistente_investigacion, rama main, commits 0522dbd y c428bf4
Fecha: 2026-12-02
Hora del primer registro: 19:33 (America/Santiago)
Se siguió únicamente: README.md durante el primer recorrido de instalación y prueba. Después de encontrar el problema con la pregunta sobre A2, el revisor consultó `servicio/logica.py` para entender la redacción que acepta la API.

El colega envió un resumen de su primera ejecución desde un clon nuevo. Mencionó un registro más extenso llamado `registro_verificacion_cruzada.md`, pero ese archivo no se adjuntó a este repositorio. Los resultados de abajo recogen solo las salidas y los hechos que comunicó. Después de corregir el README, hizo una segunda prueba desde otro clon; su resultado queda al final de este documento.

## Resultado por criterio

- VC-1 (clon limpio): PASA - clonó el commit 0522dbd en otra carpeta. La primera ruta de Windows dio `Filename too long`; en una ruta más corta el clon terminó y empezó sin `.env` ni `.venv`.
- VC-2 (configuración documentada): PASA - encontró `.env.example` con `API_KEY` vacía, `MODEL_NAME` y `ENTORNO`; pudo preparar la configuración siguiendo el README.
- VC-3 (arranque con un comando): PASA - `docker compose config --quiet` no mostró errores y `docker compose up -d --build --wait` levantó la API y la interfaz.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró ambos servicios `healthy`; respondió `/salud` en los puertos 8000 y 8080.
- VC-5 (comportamiento verificable): PASA - cargó el TXT y recibió la respuesta `cada 10 minutos` con `plan_transito.txt`. Después de apagar los servicios de la prueba manual, `python verificar_stack.py` terminó 7 de 7, incluidos 16 de 16 casos HTTP. La pregunta sobre A2 con otra redacción produjo la abstención y quedó como hallazgo.
- VC-6 (sin secretos y apagado limpio): PASA - `python buscar_secretos.py` terminó 5 de 5 para `asistente-investigacion/api:0.4` y 5 de 5 para `asistente-investigacion/interfaz:0.1`. `docker compose down` retiró los servicios de su clon. Dejó intactos dos contenedores detenidos que ya existían antes de la prueba.

## Hallazgos y decisiones

- Hallazgo 1 (VC-5): el README nombraba el caso de la toma A2, pero no daba la pregunta exacta; `¿Qué filtro se usó en la toma A2?` devolvió falta de información porque esta API de práctica reconoce solo `¿Qué filtro figura en la toma A2?`.
  Decisión: aceptado - el README ahora muestra la pregunta exacta y aclara que las consultas de esta etapa son dos casos fijos, no preguntas libres sobre cualquier texto.
- Hallazgo 2 (VC-5): el recorrido manual del README no cargaba `docs/datos_prueba/registro_sesion.md`, necesario para responder sobre A2.
  Decisión: aceptado - se agregó la carga del Markdown antes de esa consulta y el resultado esperado con su fuente.
- Hallazgo 3 (VC-3): la prueba de la API sola usa `asistente-investigacion:0.4`, mientras Compose crea `asistente-investigacion/api:0.4`; el README no explicaba la diferencia.
  Decisión: aceptado - se aclaró qué etiqueta corresponde a cada forma de ejecutar la API y cuál revisar junto con la interfaz.
- Hallazgo 4 (VC-2): PowerShell 5.1 mostró mal un acento en los comentarios de `.env.example` al leer UTF-8 sin BOM.
  Decisión: aplazado - afecta la lectura de un comentario en esa versión de PowerShell; las variables y sus valores se interpretaron bien y no bloqueó el arranque.
- Hallazgo 5 (VC-1): Git rechazó el primer clon con `Filename too long` dentro de una ruta larga de Windows.
  Decisión: aceptado - el revisor completó el clon en una ruta corta y se añadió esa solución a Problemas frecuentes del README.

## Comprobación posterior del autor

Después de corregir el README, el autor probó el commit publicado `c428bf4` desde otra carpeta. El clon empezó sin `.env` ni `.venv`; preparó ambos siguiendo el README. La API y la interfaz quedaron `healthy`. Cargó `plan_transito.txt` y `registro_sesion.md`: las dos preguntas de práctica respondieron con sus fuentes. La pregunta de una letra dio 422 y una pregunta fuera del material devolvió fuentes vacías.

Desde ese mismo clon, los dos Dockerfiles dieron 7 de 7 cada uno; la revisión de secretos dio 5 de 5 para cada imagen, `verificar_stack.py` dio 7 de 7 con los 16 casos HTTP, `ensayo_red_compose.py` dio 2 de 2 y `verificar_entrega.py` dio 7 de 7. Al final, `docker compose ps` quedó vacío y `git status --short --branch` mostró `main...origin/main` sin cambios.

## Segunda revisión del colega

El colega clonó el commit `c428bf4` en una carpeta nueva llamada `vc-rev2` y volvió a seguir el README como única guía. Informó que los seis criterios pasaron. El bloque nuevo de la toma A2 funcionó al copiarlo tal cual: devolvió `El filtro de la toma A2 es rojo.` con `registro_sesion.md`, sin necesidad de abrir `servicio/logica.py`. También confirmó que la explicación de las etiquetas de las imágenes y la nota sobre clonar en una ruta corta resolvieron los otros hallazgos aceptados.

En esa segunda prueba, los Dockerfiles dieron 7 de 7 cada uno; secretos, 5 de 5 para ambas imágenes; `verificar_imagen.py`, 6 de 6; `verificar_stack.py`, 7 de 7 con 16 de 16 casos HTTP; el ensayo de red, 2 de 2; y `verificar_entrega.py`, 7 de 7. `verificar_stack.py` se ejecutó después de apagar los servicios del recorrido manual. Además, reconstruyó ambas imágenes con `docker compose build --no-cache` y repitió el control de secretos: 5 de 5 en las dos. Terminó sin contenedores ni red del proyecto; `git status --porcelain` quedó vacío en su clon.

El comentario de `.env.example` todavía se ve como `VacÃ­a` en PowerShell 5.1. Es el hallazgo aplazado de la primera revisión; no afectó la configuración ni las pruebas. El colega mencionó un archivo llamado `registro_verificacion_cruzada_2.md`, que no se adjuntó aquí; este resumen se basa en el resultado que envió.
