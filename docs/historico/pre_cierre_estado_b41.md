# Revisión del cierre del Bloque 41

Esta actividad pide reunir una ejecución que ya funcione, identificar el código y dejar claro qué piezas atendieron. Nuestra API aún tiene tres escenarios pendientes. El registro sirve para ver ese estado; todavía no lo presento como una ejecución completa.

## Qué está preparado

- `registrar_ejecucion.py` mide la corrida y conserva las notas escritas debajo de `AUTO:FIN`.
- `verificar_registro.py` comprueba REG-1 a REG-6 sin arrancar Docker.
- `docs/respaldos.md` describe el reemplazo temporal y cuándo se retira.
- Las pruebas del verificador provocan errores sobre textos inventados y repositorios temporales. Sus commits pertenecen solo a esos repositorios de ensayo.

El registro real se revisa con `python verificar_registro.py`. Las pruebas aisladas se ejecutan con `python -m pytest tests/test_verificar_registro.py -q`. Un 6/6 del documento inventado prueba que el verificador acepta un caso válido; no es un resultado de nuestra API.

## Resultado local del 3 de diciembre de 2026

La regeneración del registro ejecutó la batería completa: 143 pruebas pasaron y tres del cliente real se omitieron. El archivo del verificador contiene 30 pruebas de aceptación y rechazo, todas aprobadas. Los escenarios por la interfaz dieron 11/14 y `verificar_ejecucion.py`, 4/5.

`verificar_registro.py` dio 4/6, con código de salida 1: pasaron REG-1, REG-2, REG-5 y REG-6; fallaron REG-3 y REG-4 por las razones descritas abajo. El control `buscar_secretos.py` dio 5/5 sobre el proyecto y la imagen de la API. La composición se apagó después de la medición. Los archivos siguen locales, sin confirmar el código ni subirlo.

## Dos controles que todavía no pasan

REG-3 señala que el código tiene cambios sin confirmar. Lo dejamos así mientras avanzamos localmente. Cuando cerremos la etapa habrá que escoger los archivos del proyecto, confirmar ese estado y repetir la ejecución antes de generar su registro definitivo.

REG-4 señala los escenarios E-06, E-07 y E-14 y el resultado 4/5 de `verificar_ejecucion.py`. Las tres preguntas tienen información disponible, pero las reglas temporales no entienden otra redacción ni reúnen dos fuentes. Las expectativas se mantienen.

El ejemplo de la clase solo revisa que las cifras de la tabla coincidan. Aquí REG-4 comprueba también que todos los escenarios pasen y que el verificador de ejecución registrado dé 5/5, tal como exige el prerrequisito de la actividad. Además revisa los IDs y sus categorías para que una fila repetida no sustituya a otra.

REG-3 permite actualizar documentos de evidencia, pero no ignora scripts por vivir en `docs/`. Los archivos de ensayo y la bitácora también cuentan porque participan en la medición. REG-6 revisa el texto del registro y los archivos de entorno versionados; el control de valores en el resto del proyecto sigue a cargo de `buscar_secretos.py`.

## Cómo entra nuestra idea en el siguiente paso

La siguiente mejora es conectar `POST /documentos` con un índice persistente de Chroma y hacer que `POST /consultas` recupere pasajes para Gemini. El primer ensayo usará las dos notas conocidas: permitirá comparar los mismos escenarios antes y después. Las preguntas originales se conservarán; una eventual normalización no debe cambiar nombres, cifras ni unidades.

Después incorporaremos el catálogo de tres papers y una tabla en Markdown, con Google para los embeddings, como acordamos. Probaremos preguntas naturales, datos concretos con sus fuentes, abstenciones y la apertura del índice tras reiniciar. El catálogo propio irá separado del corpus de práctica. Cambiar más adelante a embeddings locales requerirá construir de nuevo ese índice.

La actividad no pide literalmente cargar un RAG propio: ese paso responde al alcance de nuestro asistente de investigación. Su efecto se medirá en la API y se registrará cuando funcione. Aún falta que otra persona lea la evidencia actual sin ayuda; la revisión técnica de un agente no reemplaza esa lectura.
