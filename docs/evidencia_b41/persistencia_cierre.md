# Persistencia y respaldo del ensayo B41

Se detuvo únicamente la API de la copia de cierre, se archivó su volumen sin escrituras y se volvió a iniciar. Los dos documentos conservan ID, fuente, estado indexado y cantidad de fragmentos. No se reenviaron los archivos.

```json
{
  "antes": [
    {
      "documento_id": "DOC-82f57a1821ee",
      "fuente": "plan_transito.txt",
      "estado": "indexado",
      "fragmentos_indexados": 1
    },
    {
      "documento_id": "DOC-4548aeb0f373",
      "fuente": "registro_sesion.md",
      "estado": "indexado",
      "fragmentos_indexados": 3
    }
  ],
  "despues": [
    {
      "documento_id": "DOC-82f57a1821ee",
      "fuente": "plan_transito.txt",
      "estado": "indexado",
      "fragmentos_indexados": 1
    },
    {
      "documento_id": "DOC-4548aeb0f373",
      "fuente": "registro_sesion.md",
      "estado": "indexado",
      "fragmentos_indexados": 3
    }
  ]
}
```

Archivo del volumen: `D:\Proyectos\Curso_Skillnest_IA\_respaldo_cierre_b41_final_20261204_63e6070f\indice_ensayo_b41.tar.gz`.
