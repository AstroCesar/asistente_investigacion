# Verificación cruzada del despliegue

Revisor: colega de trabajo del autor
Repositorio revisado: AstroCesar/asistente_investigacion, rama main, commit 0522dbd
Fecha: 2026-12-02
Hora del registro: 19:33 (America/Santiago)
Se siguió únicamente: README.md durante el primer recorrido de instalación y prueba. Después de encontrar el problema con la pregunta sobre A2, el revisor consultó `servicio/logica.py` para entender la redacción que acepta la API.

El colega envió un resumen de su ejecución desde un clon nuevo. Mencionó un registro más extenso llamado `registro_verificacion_cruzada.md`, pero ese archivo no se adjuntó a este repositorio. Los resultados de abajo recogen solo las salidas y los hechos que comunicó. Las correcciones al README se hicieron después de su prueba; todavía falta que él las compruebe desde un clon nuevo.

## Resultado por criterio

- VC-1 (clon limpio): PASA - clonó el commit 0522dbd en otra carpeta. La primera ruta de Windows dio `Filename too long`; en una ruta más corta el clon terminó y empezó sin `.env` ni `.venv`.
- VC-2 (configuración documentada): PASA - encontró `.env.example` con `API_KEY` vacía, `MODEL_NAME` y `ENTORNO`; pudo preparar la configuración siguiendo el README.
- VC-3 (arranque con un comando): PASA - `docker compose config --quiet` no mostró errores y `docker compose up -d --build --wait` levantó la API y la interfaz.
- VC-4 (servicios sanos y alcanzables): PASA - `docker compose ps` mostró ambos servicios `healthy`; respondió `/salud` en los puertos 8000 y 8080.
- VC-5 (comportamiento verificable): PASA - cargó el TXT y recibió la respuesta `cada 10 minutos` con `plan_transito.txt`. `python verificar_stack.py` terminó 7 de 7, incluidos 16 de 16 casos HTTP. La pregunta sobre A2 con otra redacción produjo la abstención y quedó como hallazgo.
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

Después de corregir el README, `python verificar_entrega.py` dio 7 de 7. También se levantaron los dos servicios: la carga de `registro_sesion.md` y la pregunta exacta sobre A2 devolvieron `El filtro de la toma A2 es rojo.` con la fuente `registro_sesion.md`. Los servicios se apagaron al terminar. Queda probar la versión publicada desde un clon nuevo; esta comprobación propia no sustituye la segunda revisión del colega sobre las correcciones aceptadas.
