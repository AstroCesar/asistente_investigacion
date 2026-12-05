# Precisión de los resúmenes científicos

Se ajustó la instrucción general de respuesta en la copia local de la app, el 5 de diciembre de 2026. La regla pide conservar el signo de las asociaciones, sus negaciones y el grado de certeza: no confundir la falta de detección con una demostración de inexistencia, ni una diferencia no significativa con una diferencia demostrada. También conserva la distinción entre correlación y causalidad.

El ajuste no contiene nombres de artículos ni resultados prefijados. No se añadieron reglas para reconocer una pregunta concreta. El catálogo y los vectores se conservaron.

## Comprobación realizada

Se repitió una sola vez la pregunta original: «Compara brevemente las conclusiones de los dos artículos CAPOS». La respuesta fue HTTP 200 y citó las mismas dos fuentes, con exactamente los mismos pasajes completos de la comparación anterior.

Antes decía «ausencia de la correlación Mg-Al», perdiendo la dirección de la relación descrita por el artículo de Ton 2. En la repetición dice «no muestra la anti-correlación Mg-Al». También conserva que la diferencia media de [Si/Fe] entre los grupos in situ y ex situ es pequeña y estadísticamente no significativa.

Los [resultados completos de antes y después](mejora_estructura/precision_20261205/comparacion.json) y [la revisión del matiz](mejora_estructura/precision_20261205/revision.json) se conservan juntos.

## Alcance

Esta repetición comprueba el matiz pendiente en una respuesta con las mismas evidencias. Un modelo puede variar entre consultas; no se afirma que toda interpretación científica futura quede corregida ni se atribuye al cambio una tasa de mejora general. No se volvió a ejecutar la batería completa de preguntas ni la suite local de 222 pruebas: el único cambio de código fue el texto de la instrucción y su comprobación usó el modelo real.

La revisión inicial de cinco preguntas se conserva como antecedente. Esta nota documenta el ajuste posterior sin borrar el resultado parcial anterior. La app actualizada sigue en http://127.0.0.1:8093, en una copia independiente del cierre B41 y del laboratorio anterior. No se publicó nada.
