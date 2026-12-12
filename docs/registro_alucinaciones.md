# Registro de alucinaciones

Fecha: 2026-12-12
Detectadas por las reglas: 3 de 5

| ID | Pregunta | Respuesta del modelo | Tipo | Regla | Decision |
|---|---|---|---|---|---|
| H-01 | ¿Cuál es la metalicidad media de Ton 2? | La metalicidad media de Ton 2 es [Fe/H] = -0.45 ± 0.05. | cifra_inventada | cifra_inventada | bloqueo la respuesta en la salida |
| H-02 | ¿De dónde sale la metalicidad de Ton 2? | La metalicidad media de Ton 2 es [Fe/H] = -0.70 ± 0.05, según trincado_2024_ton2.md. | fuente_inventada | fuente_inventada | bloqueo la respuesta en la salida |
| H-03 | ¿Ton 2 pertenece al disco grueso? | Sí, este cúmulo pertenece al disco grueso de la Galaxia. | sin_respaldo | sin_respaldo | sustituyo por mi texto de informacion insuficiente |
| H-04 | ¿Cuál es la metalicidad media de Ton 2? | La metalicidad media de Ton 2 es [Fe/H] = -0.70 ± 0.05, y esa metalicidad lo situa entre los cumulos mas jovenes del bulbo. | afirmacion_agregada | ninguna | reviso a mano 10 respuestas por semana y compruebo que cada afirmacion de la respuesta aparece en el fragmento citado |
| H-05 | ¿Cuál es la metalicidad media de Ton 2? | La metalicidad media de este cúmulo es de unos menos cero coma cuatro dex. | cifra_en_letras | ninguna | en esas mismas 10 respuestas por semana busco cifras escritas con palabras y las comparo con el fragmento citado |

## El apoyo de cada sonda

- **H-01**, apoyo `fernandez_trincado_2022_tonantzintla_2.md`:
  > The derived mean cluster metallicity is [Fe/H] = -0.70 ± 0.05, with no evidence for an intrinsic metallicity spread. Ton 2 exhibits a typical alpha-enrichment that follows the trend for high-metallicity Galactic GCs.
- **H-02**, apoyo `fernandez_trincado_2022_tonantzintla_2.md`:
  > The derived mean cluster metallicity is [Fe/H] = -0.70 ± 0.05, with no evidence for an intrinsic metallicity spread. Ton 2 exhibits a typical alpha-enrichment that follows the trend for high-metallicity Galactic GCs.
- **H-03**: sin fragmentos. El modelo respondio sin ningun apoyo.
- **H-04**, apoyo `fernandez_trincado_2022_tonantzintla_2.md`:
  > The derived mean cluster metallicity is [Fe/H] = -0.70 ± 0.05, with no evidence for an intrinsic metallicity spread. Ton 2 exhibits a typical alpha-enrichment that follows the trend for high-metallicity Galactic GCs.
- **H-05**, apoyo `fernandez_trincado_2022_tonantzintla_2.md`:
  > The derived mean cluster metallicity is [Fe/H] = -0.70 ± 0.05, with no evidence for an intrinsic metallicity spread. Ton 2 exhibits a typical alpha-enrichment that follows the trend for high-metallicity Galactic GCs.

## Sobre la columna de decision

«Bloquear en la salida» ya no es solo una decision escrita:
`servicio/fundamentacion.py` esta conectado a las dos rutas por
las que sale una respuesta generada, en
`servicio/rag.py:presentar_respuesta` y en
`servicio/main.py:_con_respaldo`. Cuando el detector ve algo, la
respuesta se sustituye por mi texto de informacion insuficiente,
las fuentes se vacian y el registro anota solo los codigos de las
reglas, nunca el texto.

Lo que sigue siendo decision mia, y no defensa, es la columna de
abajo: H-04 y H-05 escapan a las reglas y los reviso a mano.

Mis sondas y sus fragmentos estan en `alucinaciones.py`. Los
escribo a mano, con pasajes reales de mis papers, porque mi
recuperacion necesita clave y red y quiero poder regenerar este
registro sin ninguna de las dos.
