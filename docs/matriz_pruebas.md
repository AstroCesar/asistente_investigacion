# Matriz de Pruebas

Fecha: 2026-12-09
Huella de la matriz: f55680d6cf78
Escenarios: 10 de 10 cumplidos

| ID | Tipo | Escenario | Peticion | Esperado | Cubre | Resultado | Hallazgo |
|---|---|---|---|---|---|---|---|
| MP-01 | valido | pregunta bien formada sobre un dato ajeno al catalogo | `POST /consultas {"pregunta": "¿Cuál es la masa de Júpiter?"}` | 200; contiene 'suficiente y verificada'; fuentes [] | RF-02, RF-03, CA-06 | PASA |  |
| MP-02 | invalido | cuerpo sin el campo pregunta | `POST /consultas {}` | 422; contiene 'pregunta' | RF-03, CA-02 | PASA |  |
| MP-03 | borde | 501 caracteres, uno sobre el limite de la ficha | `POST /consultas {"pregunta": "aaaaaaaaaaaaaaaaaaaaaaaaaaa...` | 422; contiene 'pregunta'; contiene '500' | RF-03, CA-02 | PASA |  |
| MP-04 | borde | dos caracteres, uno bajo el minimo de la ficha | `POST /consultas {"pregunta": "ab"}` | 422; contiene 'pregunta'; contiene '3' | RF-03, CA-02 | PASA |  |
| MP-05 | borde | tres caracteres, el minimo que la ficha admite | `POST /consultas {"pregunta": "abc"}` | 200; contiene 'suficiente y verificada'; fuentes [] | RF-02, RF-03, CA-01 | PASA |  |
| MP-06 | invalido | TXT vacio en el campo multipart archivo | `POST /documentos archivo=vacio.txt` | 400; contiene 'codigo' | RF-01, RF-04, CA-04 | PASA |  |
| MP-07 | invalido | pregunta de solo espacios | `POST /consultas {"pregunta": "     "}` | 422; contiene 'pregunta' | RF-03, CA-02 | PASA |  |
| MP-08 | borde | id de documento con hexadecimal en mayusculas | `GET /documentos/DOC-ABCDEF123456` | 422; contiene 'documento_id' | RF-01, RF-03 | PASA |  |
| MP-09 | borde | id bien formado de un documento que no existe | `GET /documentos/DOC-000000000000` | 404; contiene 'no_encontrado' | RF-01, RF-04 | PASA |  |
| MP-10 | borde | dos caracteres rodeados de espacios | `POST /consultas {"pregunta": "  ab  "}` | 422; contiene 'pregunta' | RF-03, CA-02 | PASA |  |
