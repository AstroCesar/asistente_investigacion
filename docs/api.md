# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

Estas 4 operaciones son toda la API. No hay autenticacion: quien alcanza la direccion puede llamarla. No hay forma de listar ni de retirar los documentos cargados. Tampoco hay un parametro que limite una consulta a un documento concreto: se puede pedir dentro del texto de la pregunta, pero eso es una peticion al modelo y no una garantia. Los limites del proveedor no se traducen a un estado propio: cuando el modo real no puede responder, esta API devuelve un 503. Un 504 no lo produce esta API; viene del proveedor o de lo que haya por el camino.

Las respuestas de abajo son las del modo de practica, sin indice y sin clave. Es lo que se obtiene al arrancar sin un archivo `.env`, porque `MODELO` vale `simulado` cuando nadie la define; la plantilla `.env.example` trae `MODELO=real`, asi que copiada tal cual el servicio pide el modo real. En practica no se rellenan `evidencias` ni `catalogo`, y por eso no aparecen en los JSON de abajo aunque el contrato los declare. Los ejemplos que llevan una linea con `MODELO=real` piden el modo real sin configurarlo, para mostrar como se ve ese fallo.

## GET /salud

Comprobar el servicio.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modo real solicitado no está disponible. |

**Cuerpo de la respuesta correcta**

| Campo | Tipo | Descripcion |
|-------|------|-------------|
| `catalogo` | texto o nulo | Catálogo seleccionado en el modo real. |
| `estado` | texto | Estado de la configuración local del servicio. |
| `modelo_activo` | texto | Modo que atiende consultas: simulado, respaldo o real. |
| `entorno` | texto | Entorno declarado al arrancar el contenedor. |
| `modelo` | texto | Indica si la clave está presente, sin mostrarla. |

**Ejemplos**

#### E-01. El servicio esta listo

```
curl -s http://127.0.0.1:8000/salud
```

Respuesta: estado **200**.

```json
{
  "estado": "ok",
  "modelo_activo": "simulado",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

#### E-02. Se pidio el modo real y no hay clave

```
# MODELO=real
# sin API_KEY
curl -s http://127.0.0.1:8000/salud
```

Respuesta: estado **503**.

```json
{
  "estado": "error",
  "modelo_activo": "ninguno",
  "motivo": "falta API_KEY",
  "entorno": "desarrollo",
  "modelo": "sin clave"
}
```

## POST /documentos

Cargar un documento de texto.

Indexa el texto en modo real; en práctica conserva la carga temporal.

**Cuerpo (multipart/form-data)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `archivo` | archivo que se sube | Archivo TXT o Markdown guardado en UTF-8, preparado por la persona. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 201 | Documento cargado. |
| 400 | Archivo inválido. |
| 422 | Entrada inválida. |

**Cuerpo de la respuesta correcta**

| Campo | Tipo | Descripcion |
|-------|------|-------------|
| `revision_recuperacion` | objeto o nulo | Revisión local de estructura y acceso a apartados; no valida respuestas científicas. |
| `documento_id` | texto | Identificador opaco para consultar esta carga. |
| `fuente` | texto | Nombre del archivo recibido. |
| `estado` | texto | Dónde quedó guardado el contenido en esta etapa. |
| `fragmentos_indexados` | numero | Fragmentos persistidos en Chroma; cero en los modos de práctica. |

**Ejemplos**

#### E-03. Un archivo que se carga bien

```
curl -s -X POST http://127.0.0.1:8000/documentos \
  -F "archivo=@docs/datos_prueba/registro_sesion.md"
```

Respuesta: estado **201**.

```json
{
  "revision_recuperacion": null,
  "documento_id": "DOC-4548aeb0f373",
  "fuente": "registro_sesion.md",
  "estado": "en_memoria",
  "fragmentos_indexados": 0
}
```

#### E-04. Un archivo vacio

```
curl -s -X POST http://127.0.0.1:8000/documentos \
  -F "archivo=@vacio.md"
```

Respuesta: estado **400**.

```json
{
  "codigo": "archivo_invalido",
  "mensaje": "El archivo está vacío."
}
```

#### E-05. Falta el campo archivo

```
curl -s -X POST http://127.0.0.1:8000/documentos
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "archivo",
      "problema": "Field required"
    }
  ]
}
```

#### E-13. El mismo archivo cargado otra vez

```
curl -s -X POST http://127.0.0.1:8000/documentos \
  -F "archivo=@docs/datos_prueba/registro_sesion.md"
```

Respuesta: estado **201**.

```json
{
  "revision_recuperacion": null,
  "documento_id": "DOC-4548aeb0f373",
  "fuente": "registro_sesion.md",
  "estado": "en_memoria",
  "fragmentos_indexados": 0
}
```

## GET /documentos/{documento_id}

Ver un documento cargado.

Devuelve los datos de la carga, sin mostrar el texto del archivo.

**Parametro de ruta**

| Nombre | Regla | Descripcion |
|--------|-------|-------------|
| `documento_id` | formato `^DOC-[0-9a-f]{12}$` | Identificador entregado al cargar el archivo. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 404 | El documento no existe. |
| 422 | Entrada inválida. |

**Cuerpo de la respuesta correcta**

| Campo | Tipo | Descripcion |
|-------|------|-------------|
| `revision_recuperacion` | objeto o nulo | Revisión local de estructura y acceso a apartados; no valida respuestas científicas. |
| `documento_id` | texto | Identificador opaco para consultar esta carga. |
| `fuente` | texto | Nombre del archivo recibido. |
| `estado` | texto | Dónde quedó guardado el contenido en esta etapa. |
| `fragmentos_indexados` | numero | Fragmentos persistidos en Chroma; cero en los modos de práctica. |

**Ejemplos**

#### E-06. Ver un documento que se cargo

```
curl -s http://127.0.0.1:8000/documentos/DOC-4548aeb0f373
```

Respuesta: estado **200**.

```json
{
  "revision_recuperacion": null,
  "documento_id": "DOC-4548aeb0f373",
  "fuente": "registro_sesion.md",
  "estado": "en_memoria",
  "fragmentos_indexados": 0
}
```

#### E-07. Un documento que no existe

```
curl -s http://127.0.0.1:8000/documentos/DOC-000000000000
```

Respuesta: estado **404**.

```json
{
  "codigo": "no_encontrado",
  "mensaje": "No encuentro el documento DOC-000000000000."
}
```

#### E-08. Un identificador mal formado

```
curl -s http://127.0.0.1:8000/documentos/1001
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "documento_id",
      "problema": "String should match pattern '^DOC-[0-9a-f]{12}$'"
    }
  ]
}
```

## POST /consultas

Consultar los archivos cargados.

Consulta los pasajes del catálogo o las reglas de práctica según el modo activo.

**Cuerpo (JSON)**

| Campo | Regla | Descripcion |
|-------|-------|-------------|
| `pregunta` | 3 a 500 caracteres | Pregunta sobre los archivos cargados, entre 3 y 500 caracteres. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 422 | Entrada inválida. |
| 503 | Modo real no disponible. |

**Cuerpo de la respuesta correcta**

| Campo | Tipo | Descripcion |
|-------|------|-------------|
| `evidencias` | lista o nulo | Evidencias de la ruta RAG: pasajes originales seleccionados por el modelo, o datos de estructura local con el conteo, la seccion y la version del archivo. |
| `respuesta` | texto | Texto de la respuesta o aviso de información insuficiente. |
| `fuentes` | lista | Nombres de los archivos cargados que respaldan la respuesta; vacía si no hay. |

**Ejemplos**

#### E-09. Una pregunta que los archivos responden

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Qué filtro figura en la toma A2?"}'
```

Respuesta: estado **200**.

```json
{
  "respuesta": "El filtro de la toma A2 es rojo.",
  "fuentes": [
    "registro_sesion.md"
  ]
}
```

#### E-10. Una pregunta legitima que no esta en los archivos

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Cuál es la masa de Júpiter?"}'
```

Respuesta: estado **200**.

```json
{
  "respuesta": "No tengo información suficiente y verificada para responder esto.",
  "fuentes": []
}
```

#### E-11. El campo se llama distinto

```
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"question": "¿Qué filtro figura en la toma A2?"}'
```

Respuesta: estado **422**.

```json
{
  "codigo": "entrada_invalida",
  "mensaje": "La petición no cumple el formato esperado.",
  "campos": [
    {
      "campo": "pregunta",
      "problema": "Field required"
    }
  ]
}
```

#### E-12. Se pidio el modo real y no hay clave

```
# MODELO=real
# sin API_KEY
curl -s -X POST http://127.0.0.1:8000/consultas \
  -H "Content-Type: application/json" \
  -d '{"pregunta": "¿Qué filtro figura en la toma A2?"}'
```

Respuesta: estado **503**.

```json
{
  "codigo": "modelo_no_disponible",
  "mensaje": "El modo solicitado no está disponible: falta API_KEY."
}
```

## Formato de los errores

Tienen esta forma `POST /documentos 400`, `POST /documentos 422`, `GET /documentos/{documento_id} 404`, `GET /documentos/{documento_id} 422`, `POST /consultas 422`, `POST /consultas 503`.

No la tienen `GET /salud 503`: informan su estado en su propio cuerpo, como se ve en el ejemplo de esa operacion.

Sus campos son:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable para identificar el error. |
| `mensaje` | Explicación breve para quien usa la API. |
| `campos` | Detalle de los campos inválidos, si corresponde. |

## Lo que este documento no muestra

- Los cuerpos que solo rellena el modo real: `catalogo` en la salud, `evidencias` con contenido y `revision_recuperacion` con contenido. Aqui salen vacios o ausentes porque el modo de practica no los produce.
- El limite de tamano de un archivo. No hay uno declarado en el contrato, asi que tampoco lo invento aqui.
- Que estado y que cuerpo llegan si la indexacion falla en modo real, por ejemplo por cuota del proveedor. Ese camino no se puede ejecutar sin gastar cuota, y un ejemplo escrito a mano es justo lo que este documento evita.
