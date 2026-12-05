"""Exporta el texto activo para el ensayo, sin llamar al proveedor ni reindexar."""

import json
import os
from pathlib import Path


def exportar():
    import chromadb
    from chromadb.config import Settings
    from servicio.rag import Catalogo
    directorio = Path(os.getenv("RAG_DIRECTORIO", "datos_rag"))
    nombre = os.getenv("RAG_CATALOGO", "ensayo")
    cliente = chromadb.PersistentClient(path=str(directorio), settings=Settings(anonymized_telemetry=False))
    coleccion = cliente.get_collection("catalogo-" + nombre, embedding_function=None)

    class SoloLectura:
        modelo_embeddings = coleccion.metadata["embedding_firma"].rsplit(":", 1)[0]

        def vectores(self, *args, **kwargs):
            raise RuntimeError("Esta exportación no permite llamadas de embeddings.")

    catalogo = Catalogo(directorio, nombre, SoloLectura())
    ventanas = {}
    for documento in catalogo.inventario():
        id_ = documento["documento_id"]
        datos = catalogo.indice.get(where={"$and": [{"documento_id": id_}, {"huella": catalogo.activos[id_]}]},
                                   include=["documents", "metadatas"])
        ventanas[id_] = {str(m["ordinal"]): t for m, t in zip(datos["metadatas"], datos["documents"])}
    return {"versiones_activas": dict(catalogo.activos), "ventanas": ventanas, "fragmentos": catalogo.indice.count()}


if __name__ == "__main__":
    print(json.dumps(exportar(), ensure_ascii=True))
