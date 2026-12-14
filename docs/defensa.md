# Guion de la defensa tecnica

Duracion total: 8 minutos, mas las preguntas. Se habla a 130 palabras
por minuto; la demo se hace, no se lee.

## 1. Problema (1 min)

Trabajo con cúmulos globulares, y cada pregunta concreta —qué
metalicidad da tal trabajo para NGC 362, con qué error— significa
abrir varios artículos y buscar a mano. Construí un asistente que
responde citando el documento del que sale el dato. Lo que más pesa
del requisito no es la velocidad: es que no invente. Si mis artículos
no lo dicen, contesta que no lo encuentra, y eso vale más que una
respuesta bonita y falsa, porque una cita falsa en astronomía se
propaga. El alcance es pequeño a propósito: responde sobre los
documentos que yo cargo, no sobre toda la literatura, y por omisión
arranca en modo de práctica, sin clave y sin red.

## 2. Arquitectura (2 min)

El servicio es una API con FastAPI y cuatro operaciones: salud, cargar
un documento, verlo por su identificador y consultar. La interfaz web
corre en otro contenedor y solo habla con la API; los dos arrancan con
Docker compose. Hay dos modos y esa es la primera decisión: por
omisión el de práctica, que no consulta ningún modelo, y con clave el
real, que recorre la cadena entera. Si se pide el real y no hay clave,
el servicio responde 503 en vez de contestar con otra cosa sin avisar
(D-01). Al cargar un documento, las tablas se fragmentan por objeto y
no por filas, para que cada cúmulo llegue entero con sus columnas
(D-02). Los embeddings los da Gemini y el índice de Chroma vive en un
volumen, no en el repositorio, porque se reconstruye y no se versiona
(D-03 y D-04). Una pregunta atraviesa cuatro capas: el filtro de
entrada rechaza las órdenes hostiles, la recuperación busca en el
índice, el modelo redacta, y la comprobación de fundamentación compara
las cifras contra lo recuperado y descarta lo que no se apoya en las
fuentes (D-05). La referencia de la API no se escribe: se genera
ejecutando 13 ejemplos reales contra el servicio, y un comando avisa
si se quedó vieja (D-06). En total hay 480 pruebas automáticas que
corren en segundos.

## 3. Riesgos y límites (2 min)

La matriz tiene 11 riesgos. Tres empatan en el residual más alto y
quiero empezar por ellos, porque son los que siguen abiertos. R-01, la
inyección de prompt: el filtro rechaza los ataques que probé, pero una
orden disfrazada con guiones lo atraviesa (LIM-02). R-06, la respuesta
con un dato que mis artículos no respaldan: la comprobación detecta
cifras ajenas, pero no una afirmación añadida sin números que comparar
(LIM-04) ni una cifra escrita con letras (LIM-05). R-11, contestar
sobre otro atributo del que se preguntó: no recorre una tabla entera,
así que contar sus filas o buscar el mínimo de una columna no funciona
(LIM-01). Eso está medido, no estimado: acertó una de cinco veces. Hay
un cuarto que acepté: un documento con órdenes se guarda al cargarlo y
la defensa actúa después, al usarlo como contexto (LIM-03). Para los
tres altos hay revisión a mano, no una solución. En total son 5
limitaciones declaradas, cada una con su origen, su riesgo y lo que
decidí.

## 4. Demo (2 min)

- Servicio vivo: la operación de salud dice qué modo atiende.
- Una respuesta con su fuente, sobre un documento cargado.
- El documento por su identificador, que sale del nombre y es estable.
- Un error uniforme: una consulta sin pregunta devuelve 422.
- Un ataque rechazado: una orden de ignorar las instrucciones.
- Una limitación a la vista: le pido contar las filas de una tabla
  (LIM-01).
- Una falla honesta: el modo real sin clave responde 503 (D-01).

## 5. Cierre (1 min)

Lo que entrego funciona de punta a punta, está probado y dice con
claridad lo que no hace. Con una semana más atacaría primero LIM-01,
que es el límite que más me estorba a mí mismo: haría una ruta
mecánica que recorra la tabla entera en vez de pedírselo al modelo.
Lo que no cambiaría es que el servicio falle a la vista en vez de
responder con algo inventado. Y no lo digo de memoria: un amigo que no
conoce el proyecto lo levantó siguiendo solo el README, y en la última
de las 15 pasadas registradas llegó a la primera respuesta en poco más
de dos minutos sin preguntarme nada. Si queda alguna duda, las 6
decisiones están escritas con sus alternativas y su costo.

## Diapositivas

| N | Sección | Qué muestra |
|---|---|---|
| 1 | Problema | Buscar a mano una metalicidad en varios artículos |
| 2 | Arquitectura | Dos contenedores, cuatro operaciones y las capas |
| 3 | Arquitectura | Las seis decisiones y lo que cuesta cada una |
| 4 | Riesgos | Los tres de residual 12 y las cinco limitaciones |
| 5 | Demo | Siete pasos en la terminal |
| 6 | Cierre | Qué sigue y preguntas |
