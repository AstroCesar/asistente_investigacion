"""Datos que recibe y devuelve la API de este primer hito."""

from pydantic import BaseModel, ConfigDict, Field


class Consulta(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    pregunta: str = Field(
        min_length=3,
        max_length=500,
        description="Pregunta sobre los archivos cargados, entre 3 y 500 caracteres.",
        examples=["¿Cada cuánto se planifican las tomas?"],
    )


class Respuesta(BaseModel):
    evidencias: list[dict] | None = Field(default=None, description="Evidencias de la ruta RAG: pasajes originales seleccionados por el modelo, o datos de estructura local con el conteo, la seccion y la version del archivo.")
    respuesta: str = Field(description="Texto de la respuesta o aviso de información insuficiente.")
    fuentes: list[str] = Field(
        description="Nombres de los archivos cargados que respaldan la respuesta; vacía si no hay."
    )


class DocumentoCargado(BaseModel):
    revision_recuperacion: dict | None = Field(default=None, description="Revisión local de estructura y acceso a apartados; no valida respuestas científicas.")
    documento_id: str = Field(description="Identificador opaco para consultar esta carga.")
    fuente: str = Field(description="Nombre del archivo recibido.")
    estado: str = Field(description="Dónde quedó guardado el contenido en esta etapa.")
    fragmentos_indexados: int = Field(description="Fragmentos persistidos en Chroma; cero en los modos de práctica.")


class Salud(BaseModel):
    catalogo: str | None = Field(default=None, description="Catálogo seleccionado en el modo real.")
    estado: str = Field(description="Estado de la configuración local del servicio.")
    modelo_activo: str = Field(description="Modo que atiende consultas: simulado, respaldo o real.")
    entorno: str = Field(description="Entorno declarado al arrancar el contenedor.")
    modelo: str = Field(description="Indica si la clave está presente, sin mostrarla.")


class CampoInvalido(BaseModel):
    campo: str = Field(description="Campo de la petición que no cumple una regla.")
    problema: str = Field(description="Regla que no se cumplió.")


class ErrorRespuesta(BaseModel):
    codigo: str = Field(description="Código estable para identificar el error.")
    mensaje: str = Field(description="Explicación breve para quien usa la API.")
    campos: list[CampoInvalido] | None = Field(
        default=None, description="Detalle de los campos inválidos, si corresponde."
    )
