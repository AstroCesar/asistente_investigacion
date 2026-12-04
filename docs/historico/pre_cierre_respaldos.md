# Componente de respaldo de la API

La API todavía no conecta el cliente de Gemini a `POST /consultas`. En esta etapa, la respuesta de práctica lee dos datos de los archivos cargados en memoria. Esa misma pieza puede actuar como respaldo mientras se integra el modelo real, pero solo cuando se pide expresamente.

## Inventario de esta etapa

| Pieza | Estado actual | Papel en las consultas |
|---|---|---|
| API e interfaz | reales | Reciben y transmiten las peticiones HTTP. |
| Carga TXT y Markdown | real, temporal | Guarda el texto en memoria; se pierde al reiniciar. |
| Respuesta de práctica | simulada a propósito | Reconoce dos preguntas y cita el nombre del archivo cargado. |
| Notas de ensayo | simuladas a propósito | Aportan los datos de los escenarios. |
| Cliente Gemini en esta API | incompleto | Todavía no recibe los pasajes recuperados ni responde por `POST /consultas`. |
| RAG del Gate 2 | real, separado | Consulta su corpus fijo por consola; no usa los archivos cargados en la API. |

El único reemplazo de esta lección cubre al cliente incompleto de la API. La interfaz y la carga no necesitan un respaldo, y el RAG separado no se presenta como si ya atendiera las consultas HTTP.

| Pieza incompleta | Respaldo | Contrato | Activación | Cómo se ve | Condición de retiro |
|---|---|---|---|---|---|
| Consulta con Gemini y recuperación del catálogo | `ModeloRespaldo` en `servicio/respaldo.py` | `responder(pregunta)` devuelve `(texto, fuentes)`; sin un dato comprobado se abstiene y deja las fuentes vacías | `MODELO=real` y `PERMITIR_RESPALDO=1` | `/salud` informa `modelo_activo: respaldo`; el registro de ejecución lee ese dato | El cliente real responde a través de la API, recupera pasajes de un índice persistente y supera las mismas pruebas de contrato sin omisiones |

El modo normal es `MODELO=simulado`: usa las dos preguntas de práctica, sin activar un respaldo. Con `MODELO=real` y sin permiso, la API informa 503 si el cliente real no está listo. La interfaz transmite ese estado. Con permiso, las reglas de práctica atienden como respaldo y la salud lo declara. Una clave presente por sí sola no convierte al cliente incompleto en un modelo listo.

El respaldo **no demuestra** que Gemini entienda preguntas naturales ni que los papers estén indexados. Los tres papers y la tabla preparados para el catálogo propio siguen fuera de esta ejecución. Cuando se conecte el índice y se pruebe la ruta real, habrá que retirar este respaldo o conservarlo únicamente para pruebas identificadas como tales.
