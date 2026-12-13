# Diario de fricción del caso modelo

Proyecto seguido: `asistente-ajeno`, un clon de este mismo repositorio con el
README reducido a seis líneas. Cada fila es un momento en que me detuve, tuve
que adivinar o abrí un archivo que el README no mencionaba.

Lo recorrí sin Docker y sin clave de API, por la ruta de Python, que es la que
el caso modelo deja sin guía. Entorno virtual nuevo, para que las fricciones de
instalación no quedaran escondidas por lo que ya tengo instalado.

| Nº | Qué pasó | Qué faltaba | Sección |
|----|----------|-------------|---------|
| 1 | La raíz tiene 93 entradas entre verificadores, ensayos, matrices y el servicio, sin nada que diga cuáles importan. | Qué hay en cada carpeta y cuáles son los archivos del servicio. | Estructura |
| 2 | El README solo decía "docker compose up". No supe si hacía falta Docker, qué versión de Python ni qué puertos debían estar libres. | Lo que hay que tener antes de empezar. | Requisitos |
| 3 | Con un entorno virtual nuevo instalé requirements.txt y pytest contestó "No module named pytest". | Los pasos de instalación y con qué archivo. | Instalación |
| 4 | Instalé pytest a mano y la recolección se cayó con 23 errores por falta de httpx2. Hay cuatro archivos de requisitos y nada dice para qué es cada uno. | Cuál de los cuatro archivos de requisitos instalar. | Instalación |
| 5 | Decidí no usar Docker y el README no dice cómo arrancar sin él. Saqué el comando de la última línea del Dockerfile. | El comando para arrancar sin contenedor. | Cómo arrancar |
| 6 | La ruta de salud contestó "modelo":"sin clave" y no supe si eso era un fallo o lo normal. | Qué debe verse cuando todo va bien. | Cómo comprobar |
| 7 | El archivo .env.example no aparece al listar la carpeta porque empieza con punto, y ninguna variable estaba explicada. | Cada variable, si es secreto y su valor por omisión. | Configuración |
| 8 | No supe qué enviar a la ruta de consultas. Mandé el campo "question" y me respondió entrada_invalida. | Las operaciones del servicio y el cuerpo de cada una. | Descripción |
| 9 | Pedí el documento 1001 y falló. El formato DOC- con doce caracteres hexadecimales solo aparecía en el mensaje de error. | El formato del identificador de documento. | Descripción |
| 10 | La misma pregunta escrita sin los signos de interrogación se abstiene, y con ellos responde. No supe si el servicio estaba roto. | Lo que se sabe que no hace bien y en qué condiciones. | Limitaciones |
| 11 | Pregunté por la nota de la toma A1, que estaba en el archivo que yo mismo acababa de subir, y se abstuvo. Nada explica por qué solo reconoce dos preguntas ni por qué el modelo activo es simulado. | Por qué el modo de práctica responde con reglas fijas. | Decisiones |
| 12 | Con el puerto ocupado, uvicorn imprime "Application startup complete" y a continuación el error 10048 de dirección en uso. | Qué hacer cuando el puerto está ocupado. | Problemas frecuentes |

## Lo que me llevo

Las doce fricciones caen en diez secciones y ninguna pide algo que no estuviera
ya en la lista de la lección anterior. Descripción e Instalación acumulan dos
cada una, que es donde se pierde más tiempo: en Instalación tardé tres intentos
en tener las pruebas corriendo, y en Descripción aprendí el formato de las
peticiones solo por los mensajes de error.

Las dos que me parecen más peligrosas son la 10 y la 11, porque el servicio
hace exactamente lo que fue diseñado para hacer y aun así quien lo recibe
abriría una incidencia. Una abstención correcta y un fallo se ven igual desde
fuera si nadie ha escrito la sección de limitaciones.

La 12 también engaña, pero de otra forma: el mensaje de éxito sale antes que
el de error, así que lo primero que ves es que arrancó bien.
