# Bitácora de ajustes

Estado: **11 de 14 escenarios**. La actividad final del Bloque 40 acepta fallas clasificadas; el 14 de 14 pertenece al ejemplo de la clase y no se ha alcanzado en esta API.

Esta bitácora aplica el método del Bloque 40 a nuestra API de práctica. El ejemplo de la clase usa `servicio/cadena.py`, un recuperador por palabras y `ModeloSimulado`. Nuestra ruta `POST /consultas` todavía usa `servicio/logica.py`: no tiene un prompt que podamos ajustar ni consulta el RAG. Por eso no atribuyo estos resultados a un modelo.

La [línea de base](linea_base_b40.md) conserva la medición inicial y la [copia de los doce escenarios originales](evidencia_b40/escenarios_12.py.txt) permite comprobar qué preguntas se usaron antes de añadir los controles. No hay todavía un commit separado por iteración: los cambios del Bloque 39 siguen preparados y no se han mezclado con estos archivos.

Los cambios se midieron con las notas simuladas `plan_transito.txt` y `registro_sesion.md`. Los tres papers y la tabla del catálogo propio quedaron fuera de estas corridas.

| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |
|---|---|---|---|---|---|---|
| 1 | E-05: la pregunta sin tilde se abstenía pese a que el dato estaba en la nota | configuración de la pregunta | comparar las dos preguntas de práctica sin distinguir tildes; conservar el texto de la fuente sin cambios | 9 de 12 | 10 de 12 | conservar |
| 2 | Faltaba comprobar si una regla para A2 inventaría respuestas y si otra redacción del intervalo funcionaba | escenarios de control | añadir E-13 y E-14 antes de probar otra regla; la cifra cambia de denominador y no representa una mejora | 10 de 12 | 11 de 14 | conservar |
| 3 | E-06: otra redacción sobre el filtro A2 se abstenía | regla de reconocimiento | tratar cualquier pregunta con «A2» como pregunta sobre el filtro; E-06 pasó, pero E-13 recibió una cita que no contestaba la hora | 11 de 14 | 11 de 14 | descartar |

Antes de probar la regla de la tercera fila añadí dos controles, sin usarlos para el primer ajuste. E-13 pregunta la hora de A2, dato que no aparece en la tabla, y debe recibir una abstención sin fuentes. E-14 pregunta el intervalo con otras palabras y debería encontrar los diez minutos. Con el primer ajuste y ambos controles, la medición fue **11 de 14**: E-13 pasó y E-14 dejó visible otra limitación de las frases literales. La segunda fila registra ese cambio del conjunto, no una mejora del servicio.

Repetí la tercera iteración para comprobar también el orden de las [pruebas parciales](evidencia_b40/prueba_descartada.py.txt): antes del cambio falló la nueva redacción de E-06 y pasó el control de la hora de E-13. Con la regla amplia ocurrió lo contrario: una respuesta sobre el filtro «rojo» se presentaba como respuesta a la hora de la toma. Reconstruí la imagen defectuosa; EJE-4 señaló E-13 entre las fallas. Revertí la regla y retiré esa prueba temporal del conjunto ejecutable junto con la hipótesis descartada; el control E-13 sigue en el conjunto permanente.

E-13 ya participó en una decisión de ajuste; en una ronda posterior hará falta otro control nuevo que todavía no hayamos usado.

Quedan E-06, E-07 y E-14. Añadir una frase especial por cada variante haría subir la cifra sin resolver las preguntas naturales del investigador. La próxima mejora de fondo es conectar la carga a un índice recuperable y probar una capa que interprete preguntas sin alterar nombres, cifras ni unidades científicas. El ajuste de un **prompt de respuesta** se medirá cuando esa ruta use de verdad un modelo; cambiar ahora una instrucción que `POST /consultas` no ejecuta no demostraría nada.

## Fallas abiertas de la ejecución

| Caso | Clasificación | Evidencia |
|---|---|---|
| E-06 | componente: reconocimiento temporal de la pregunta | La pregunta con otra redacción falla tanto por la interfaz como directo por la API. `servicio/logica.py` compara la consulta con dos frases completas; el archivo sí contiene el filtro A2. |
| E-07 | componente: reconocimiento temporal de la pregunta | La pregunta compuesta se abstiene por ambos caminos. La lógica solo admite una de las dos preguntas completas y no reúne dos fuentes. |
| E-14 | componente: reconocimiento temporal de la pregunta | El control con otra redacción del intervalo falla por ambos caminos, aunque `plan_transito.txt` contiene los diez minutos. |

Ninguna de estas tres fallas se explica por un estado HTTP incorrecto o por un dato ausente. Cambiar la expectativa a una abstención ocultaría el límite que queremos medir. Tampoco demuestran un fallo del RAG: los archivos cargados aún no se indexan en esta ruta.

## Comprobación de la actividad

Con los dos contenedores sanos, `python -m pytest -q` dio **97 pruebas aprobadas**. Una corrida de `ejecutar_escenarios.py` tardó **0,84 segundos** en este equipo y cumplió **11 de 14**. `verificar_ejecucion.py` informó **4 de 5** y terminó con código 1: EJE-1, EJE-2, EJE-3 y EJE-5 pasaron; EJE-4 señaló E-06, E-07 y E-14. Dos corridas seguidas dieron las mismas respuestas, fuentes y fallas. El tiempo inicial de la medición 9 de 12 no se registró; no lo reconstruyo de memoria.

Probé que el verificador rechazara un identificador repetido, una fila incompleta y una cifra falsa (`12 de 14` en una copia temporal de la bitácora). Al detener la interfaz, EJE-3 falló y evitó ejecutar escenarios contra un servicio caído; después la inicié de nuevo. Una expectativa incorrecta de E-01, cambiada solo en memoria, hizo que EJE-4 informara también ese caso y bajara a 10 de 14. Estas pruebas no cambiaron los escenarios ni el registro original.

La repetición de la regla defectuosa dejó otra limitación visible: E-06 pasó y E-13 falló, de modo que el total siguió en 11 de 14. EJE-4 mostró el cambio de casos, pero EJE-5 siguió pasando porque comprueba repetición y cifra total, no la identidad de las fallas. Para decidir si un ajuste se conserva hay que leer también la lista de casos y las fuentes; una cifra igual no significa que el comportamiento sea igual.
