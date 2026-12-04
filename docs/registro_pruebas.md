# Registro de pruebas de la API
Fecha: 2026-11-30

Servicio probado: http://127.0.0.1:8000 (cliente: httpx2)

Resultado: 16 de 16 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---|---|---|
| V-01 | cargar una nota de práctica | POST /documentos archivo=ficha_nublado.txt | 201 | 201 | PASA |
| V-02 | consulta con dato y fuente de la nota cargada | POST /consultas {"pregunta": "¿Cada cuánto se planifican ... | 200 | 200 | PASA |
| V-03 | consulta sin información suficiente | POST /consultas {"pregunta": "¿Por qué brilla el Sol?"} | 200 | 200 | PASA |
| V-04 | comprobación de salud | GET /salud | 200 | 200 | PASA |
| V-05 | consultar un documento recién cargado | GET /documentos/{documento_id} | 200 | 200 | PASA |
| I-01 | falta la pregunta | POST /consultas {} | 422 | 422 | PASA |
| I-02 | CA-02: pregunta vacía | POST /consultas {"pregunta": ""} | 422 | 422 | PASA |
| I-03 | pregunta solo con espacios | POST /consultas {"pregunta": "   "} | 422 | 422 | PASA |
| I-04 | CA-02: pregunta de 600 caracteres | POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa... | 422 | 422 | PASA |
| I-05 | pregunta de tipo incorrecto | POST /consultas {"pregunta": 123} | 422 | 422 | PASA |
| I-06 | cuerpo que no es JSON válido | POST /consultas {"pregunta":  | 422 | 422 | PASA |
| I-07 | identificador de documento mal formado | GET /documentos/ABC | 422 | 422 | PASA |
| I-08 | documento que no existe | GET /documentos/DOC-000000000000 | 404 | 404 | PASA |
| I-09 | método no permitido | GET /consultas | 405 | 405 | PASA |
| I-10 | ruta que no existe | GET /ruta-inexistente | 404 | 404 | PASA |
| I-11 | extensión de archivo no admitida | POST /documentos archivo=ficha_nublado.pdf | 400 | 400 | PASA |
