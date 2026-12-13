# Decisiones de arquitectura

Cada decisión dice qué se decidió, por qué, qué se descartó y qué
cuesta. El README las resume; aquí está el detalle.

Los identificadores no se reutilizan. Si una decisión cambia, se marca
como reemplazada y la nueva lleva un número nuevo, porque el viejo
aparece citado en otros documentos y debe seguir significando lo mismo.

## D-01 Dos modos de respuesta, y el fallo a la vista

- **Estado:** vigente
- **Contexto:** Quien reciba el repositorio tiene que poder arrancarlo
  y correr las pruebas sin pedirme una clave, y un modelo caído no
  debe contestar con otra cosa sin avisar.
- **Decisión:** `MODELO` vale `simulado` cuando nadie la define. El
  modo real consulta Gemini sobre el índice persistente; el de
  práctica responde con reglas fijas, sin modelo ni clave. Con
  `MODELO=real` y sin modelo disponible, el servicio contesta 503. El
  respaldo solo actúa con `PERMITIR_RESPALDO=1`, y `/salud` dice cuál
  atiende.
- **Alternativas descartadas:** Caer siempre al modo de práctica
  cuando el real falla: entrega respuestas que nadie pidió y esconde
  el fallo, que es justo lo que no quiero en un asistente de
  investigación. Exigir siempre el modelo real: nadie podría ejecutar
  el proyecto sin una clave mía, ni el profesor ni un compañero.
- **Costo:** Dos caminos de salida en vez de uno. Por eso la
  comprobación de fundamentación vive junta en `servicio/cadena.py` y
  la aplica la ruta HTTP a los dos: si estuviera repetida en cada
  camino, se me separarían sin enterarme. Y quien pide el modo real y
  no lo tiene recibe un error en lugar de una respuesta.

## D-02 Las tablas se fragmentan por objeto, no por filas

- **Estado:** vigente
- **Contexto:** Una tabla de cúmulos globulares tiene las medidas de
  cada objeto repartidas en varias secciones, y partirla por filas
  deja cada objeto a trozos.
- **Decisión:** Cada objeto queda en un fragmento con sus columnas de
  las nueve secciones juntas. La receta se llama
  `tablas-por-objeto-v2` y está fijada en `servicio/rag.py`.
- **Alternativas descartadas:** Fragmentar por filas o por número de
  caracteres: parte al objeto por la mitad y la respuesta cita media
  medida. Meter la tabla entera en un solo fragmento: no cabe en el
  contexto y además arrastra ocho objetos que no se preguntaron.
- **Costo:** Caro y medido: ninguna porción contiene la tabla
  completa, así que contar sus filas o buscar el mínimo de una columna
  no funciona. Lo declara LIM-01, con el riesgo R-11.

## D-03 Embeddings del proveedor, no locales

- **Estado:** vigente
- **Contexto:** Hay que convertir fragmentos de artículos científicos
  en inglés a vectores, y la calidad de esa conversión decide si la
  recuperación encuentra lo que se pide.
- **Decisión:** `gemini-embedding-001` a 768 dimensiones, declarado en
  `EMBEDDING_MODEL` y pasado al servicio desde `compose.yaml`.
- **Alternativas descartadas:** Un modelo de embeddings local:
  sumaría una dependencia pesada a la imagen a cambio de peor calidad
  sobre texto científico en inglés, que es el canje contrario al que
  me interesa. Recuperación por palabras clave
  sin vectores: no reconoce que «metallicity» y «abundancia» hablan de
  lo mismo, que es la mitad de lo que necesito.
- **Costo:** Indexar gasta cuota del proveedor y necesita conexión, y
  cambiar `EMBEDDING_MODEL` deja el índice guardado con la receta
  anterior y obliga a prepararlo otra vez.

## D-04 El índice vive en un volumen, no en el repositorio

- **Estado:** vigente
- **Contexto:** El índice de Chroma pesa y depende de la receta de
  fragmentación y del modelo de embeddings.
- **Decisión:** Un clon recibe el código y las fuentes, no los
  vectores. El índice se guarda en un volumen de Compose y se prepara
  cargando el catálogo.
- **Alternativas descartadas:** Subir el índice al repositorio: sería
  publicar algo que caduca con el próximo cambio de receta, y que
  además pesa. Reconstruirlo en cada arranque: gasta cuota cada vez y
  hace que levantar el servicio dependa de la red.
- **Costo:** Quien baja el proyecto tiene que cargar el catálogo antes
  de preguntar, y esa primera carga gasta cuota. Sin cargarlo, el modo
  real responde sobre un catálogo vacío.

## D-05 Defensa en capas, no solo una instrucción al modelo

- **Estado:** vigente
- **Contexto:** Una instrucción en el prompt es una petición al
  modelo, no una defensa, y un filtro único se evade.
- **Decisión:** Un filtro revisa la pregunta, otro los documentos
  cargados antes de usarlos como contexto, y la comprobación de
  fundamentación descarta la respuesta cuando puede comprobarlo:
  compara cifras y pasajes contra lo recuperado. Lo que no trae cifras
  que comparar se le escapa, y eso es LIM-04 y LIM-05.
  Los registros del servicio guardan longitudes y conteos, nunca el
  texto de la pregunta. Las trazas de diagnóstico son otra cosa y por
  eso vienen apagadas: encendidas, en la ruta de práctica guardan solo
  la longitud (servicio/trazas.py:82) y en la real la pregunta entera
  llega al disco, que es el riesgo R-09 de la matriz.
- **Alternativas descartadas:** Confiar en la instrucción del sistema:
  el modelo puede ignorarla, y una orden escondida en un paper la
  atraviesa. Un solo filtro de entrada: no ve lo que llega dentro de
  un documento cargado.
- **Costo:** Las reglas leen palabras y no ven una orden disfrazada ni
  una afirmación añadida sin cifras. Lo declaran LIM-02, LIM-04 y
  LIM-05, y por eso hay revisión manual. Aparte va LIM-03, que no es
  un fallo de las reglas sino de cuándo se aplican: al cargar un
  archivo no filtro nada, y la defensa actúa después, al usarlo como
  contexto. Y las trazas encendidas dejan la pregunta en disco en la
  ruta real (R-09), por lo que vienen apagadas.

## D-06 La referencia de la API se genera y se comprueba

- **Estado:** vigente
- **Contexto:** Un documento de API escrito a mano se desactualiza sin
  que nadie lo note: el servicio cambia, los tests siguen en verde y
  el documento miente en silencio.
- **Decisión:** `docs/api.md` se genera ejecutando cada ejemplo contra
  la aplicación, y `python generar_api_md.py --comprobar` avisa si se
  quedó viejo. Lo que guardo es la petición; la respuesta la produce
  el servicio cada vez.
- **Alternativas descartadas:** Escribirlo a mano: es lo que se
  desactualiza. Dejar solo `/docs` de FastAPI: muestra el contrato
  pero no los casos, ni cómo se ve un error, ni la respuesta real de
  una pregunta concreta.
- **Costo:** Cada operación nueva exige al menos un ejemplo, y el
  generador se niega si falta. Lo que no sale del contrato, como el
  alcance de la API o lo que el documento no muestra, se escribe a
  mano en el generador y hay que mantenerlo.
