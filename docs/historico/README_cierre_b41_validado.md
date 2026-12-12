> **Documento histórico conservado.** Es el README que validé al cerrar el Bloque 41. Sus comandos, cifras y resultados pertenecen a esa versión. El README principal del repositorio explica el estado actual.

# Asistente de investigación

Este prototipo permite reunir las fuentes de un estudio, preguntar sobre ellas y volver al archivo que respalda cada dato. Recibe TXT y Markdown, conserva un índice de Chroma y usa Gemini para interpretar preguntas y responder con pasajes del catálogo elegido.

El trabajo busca facilitar la consulta de un conjunto acotado de artículos y tablas. Las respuestas incluyen fuentes y extractos para revisarlas. Todavía hay límites de recuperación e interpretación científica; una cita válida no garantiza por sí sola que cada afirmación sea correcta.

Esta es una revisión local para el Bloque 41. Su estado está en [la revisión del cierre](docs/revision_cierre_b41.md). El [README anterior](docs/historico/README_pre_cierre_b41.md) conserva la descripción de la API de práctica y los avances previos.

---

## Qué hace hoy la API

En modo real, `POST /documentos` indexa un archivo, `POST /consultas` busca pasajes y genera una respuesta citada, y `GET /documentos/{documento_id}` consulta los datos de una carga. El índice persiste mientras se conserve su volumen. La interfaz web permite hacer preguntas; todavía no tiene cuentas de usuario, historial de conversación ni selector visual de catálogos.

El modo simulado conserva las reglas de práctica. No interpreta libremente los papers ni demuestra el funcionamiento del RAG. El modo de respaldo se activa solo con permiso explícito cuando el cliente solicitado no puede iniciarse; se declara en `/salud`.

## Cómo funciona

La carga valida el texto, lo fragmenta, obtiene embeddings y publica su versión en Chroma. La consulta identifica su alcance, combina búsqueda semántica con palabras e identificadores y reúne los pasajes necesarios de cada fuente. Para listas, comprueba el propósito y la muestra de las tablas antes de responder con el modelo.

El RAG del Gate 2 se conserva como antecedente y prueba independiente. La nueva ruta HTTP usa el catálogo de archivos cargados; no debe confundirse con ese corpus fijo anterior.

## Requisitos

- Docker con Compose: `docker compose version`.
- Puertos 8000 y 8080 libres. Comprueba `docker ps` y, en PowerShell, `Get-NetTCPConnection -LocalPort 8000,8080 -State Listen -ErrorAction SilentlyContinue`.
- Para el modo real: conexión al proveedor y una clave de Gemini con cuota para generación y embeddings.
- Para ejecutar los verificadores locales: Python 3.11 o superior, un entorno virtual y `requirements-dev.txt`. El entorno local usado en las pruebas se identifica en el registro; la imagen usa Python 3.11.

Todos los comandos siguientes parten de la raíz de esta copia.

## Configuración

Si aún no tienes configuración local, copia el ejemplo:

```powershell
Copy-Item .env.example .env
```

Completa los valores en tu equipo. Conserva un `.env` existente y sus valores; no lo incluyas en Git ni en la imagen.

| Variable | Uso |
|---|---|
| `API_KEY` | Secreto del proveedor. Se configura localmente. Vacío permite la práctica simulada; el modo real requiere una clave. |
| `MODEL_NAME` | Modelo de generación configurado, inicialmente `gemini-3.5-flash-lite`. Su disponibilidad y cuota dependen del proveedor. |
| `ENTORNO` | Configuración de entorno; por defecto `desarrollo`. |
| `MODELO` | `simulado` o `real`. Para comprobar el RAG y cerrar esta ejecución del Bloque 41, selecciona `real`. |
| `PERMITIR_RESPALDO` | `0` mantiene visible un fallo de inicio del modo real; `1` permite el reemplazo de práctica documentado en `docs/respaldos.md`. Esta corrida se prepara con `0`. |
| `RAG_CATALOGO` | Identificador del catálogo activo, inicialmente `ensayo-b41`. Conserva ese nombre para volver a abrir sus documentos. |
| `ESCENARIOS_PAUSA_SEGUNDOS` | Opcional en el entorno de los verificadores: pausa entre escenarios, de 0 a 30 segundos. No modifica las preguntas ni cuenta como latencia HTTP. |

El nombre del servicio dentro de la red es `api`; la interfaz recibe `API_URL: http://api:8000`. No se usa localhost para llamar de un contenedor al otro.

## Cómo arrancar

```powershell
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 90
```

- API y carga de archivos: http://127.0.0.1:8000/docs
- Salud de la API: http://127.0.0.1:8000/salud
- Interfaz: http://127.0.0.1:8080

`docker compose ps` debe mostrar `api` e `interfaz` sanos. La salud indica el modo y, cuando es real, el catálogo activo. Una salud correcta comprueba el estado local; no asegura que siga disponible la cuota del proveedor.

## Cómo comprobar que funciona

Para las herramientas locales, prepara el entorno si no lo tienes:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

1. Comprueba `docker compose ps` y las dos rutas `/salud`.
2. Para el ensayo del curso, carga las dos notas:

```powershell
curl.exe -F "archivo=@docs/datos_prueba/plan_transito.txt" http://127.0.0.1:8000/documentos
curl.exe -F "archivo=@docs/datos_prueba/registro_sesion.md" http://127.0.0.1:8000/documentos
```

En modo real, cada carga debe devolver 201, `estado: indexado` y fragmentos positivos. Abre la interfaz y pregunta por el intervalo de tomas y por el filtro de A2. Los datos de estas notas son diez minutos y rojo; deben aparecer las fuentes correspondientes. Son datos simulados para comprobar el recorrido, no conclusiones astronómicas.

3. Ejecuta las comprobaciones:

```powershell
python -m pytest -q
python verificar_dockerfile.py
python verificar_dockerfile.py interfaz/Dockerfile
python buscar_secretos.py asistente-investigacion/api:0.5-b41
python buscar_secretos.py asistente-investigacion/interfaz:0.1-b41
python ejecutar_escenarios.py --destino interfaz
python verificar_ejecucion.py
```

Si el proveedor limita las consultas por ritmo, puedes espaciar la medición desde PowerShell con `$env:ESCENARIOS_PAUSA_SEGUNDOS = "5"`. La ejecución seguirá contando como fallidos los rechazos que ocurran.

El objetivo de cierre es 14/14 escenarios y 5/5 en el verificador de ejecución. El modo simulado mantiene las limitaciones de las reglas anteriores; no cambies las expectativas para hacer pasar esa ruta.

4. Antes del registro, guarda el código con un commit local. Ejecuta:

```powershell
python registrar_ejecucion.py
```

El generador ejecuta pruebas y escenarios reales y escribe entre `AUTO:INICIO` y `AUTO:FIN`. Relee y completa debajo las tres secciones manuales: `Qué se observó`, `Qué no se probó` y `Siguiente paso`. Las notas de una corrida anterior pueden haber quedado desactualizadas.

El verificador realiza dos corridas HTTP independientes. La primera sirve para comprobar los escenarios y alimentar la tabla del registro; la segunda comprueba repetibilidad. No se guardan respuestas para responder de nuevo al modelo. La medición se conserva en `docs/evidencia_b41/medicion_cierre.md`.

```powershell
python verificar_registro.py
```

El objetivo es 6/6. Los resultados válidos son los que se guarden en `docs/registro_ejecucion.md`, no las cifras de este procedimiento. No edites manualmente las cifras de la zona automática.

Los documentos para preparar y comprobar otro catálogo están en [la guía de fuentes](docs/guia_preparacion_fuentes.md) y [el procedimiento](docs/procedimiento_catalogos.md). Los tres papers y la tabla de ejemplo se conservan en `datos/catalogo_ejemplo/`. Cárgalos en un catálogo separado del ensayo del curso; las evaluaciones científicas anteriores están en `docs/evaluaciones/` y conservan sus limitaciones.

## Cómo detener

```powershell
docker compose down
```

El apagado conserva el índice. La opción `-v` elimina el volumen: no se usa para apagar conservando los documentos.

## Problemas frecuentes

- **Puerto ocupado.** Revisa qué proceso o contenedor usa 8000 u 8080 antes de detenerlo. Si cambias los puertos, actualiza las direcciones de comprobación; los escenarios permiten `API_URL_EXTERNA` e `INTERFAZ_URL_EXTERNA`.
- **Modo real sin clave.** La salud informa el motivo y puede quedar no sana. Revisa la configuración local y recrea los servicios; no publiques la clave.
- **Cuota diaria agotada.** Es un fallo de disponibilidad del proveedor, no evidencia de que el dato falte en los papers. Conserva el índice y reintenta cuando se restablezca la cuota.
- **La interfaz responde 502.** Comprueba el estado y `docker compose logs api`. El destino interno debe ser `http://api:8000`.
- **El registro dice cambios sin confirmar.** Hay que fijar el código antes de medir y generar el registro de nuevo. Un commit del documento puede venir después si no cambia el código ni los datos medidos.
- **Una consulta se abstiene con el archivo cargado.** Revisa catálogo, fuente, versión y pasajes. Los conteos de fragmentos no garantizan una buena recuperación ni una interpretación correcta.
- **Clon en ruta demasiado larga en Windows.** Usa una ruta corta para evitar el límite de nombres de archivo.

## Registro del trabajo

- [Pruebas parciales](docs/pruebas_parciales.md).
- [Bitácora de ajustes](docs/bitacora_ajustes.md).
- [Registro de ejecución](docs/registro_ejecucion.md).
- [Respaldo explícito](docs/respaldos.md).
- [Revisión del cierre del Bloque 41](docs/revision_cierre_b41.md).
- [Evaluación y mejoras de búsqueda del catálogo](docs/mejora_busqueda_20261204.md).
- [Verificación cruzada anterior del despliegue](docs/verificacion_cruzada.md), conservada como antecedente. No sustituye la lectura de este registro de cierre.

Esta revisión se mantiene local. El procedimiento no ejecuta un push ni publica automáticamente una entrega.
