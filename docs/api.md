# Referencia de la API

Generado por `generar_api_md.py`: cada respuesta es la que el servicio devuelve. No se edita a mano.

Direccion base: http://127.0.0.1:8000

Las respuestas de abajo son las del modo de practica, sin indice y sin clave, que es como arranca el servicio recien clonado. Los ejemplos que llevan una linea con `MODELO=real` piden el modo real sin configurarlo, para mostrar como se ve ese fallo.

## GET /salud

Comprobar el servicio.

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 200 | Respuesta correcta. |
| 503 | El modo real solicitado no está disponible. |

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
| `archivo` | archivo que se sube | Archivo TXT o Markdown preparado por la persona. |

**Respuestas**

| Estado | Significado |
|--------|-------------|
| 201 | Documento cargado. |
| 400 | Archivo inválido. |
| 422 | Entrada inválida. |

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

Todos los errores tienen la misma forma:

| Campo | Descripcion |
|-------|-------------|
| `codigo` | Código estable para identificar el error. |
| `mensaje` | Explicación breve para quien usa la API. |
| `campos` | Detalle de los campos inválidos, si corresponde. |
