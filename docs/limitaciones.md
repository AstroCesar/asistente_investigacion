# Limitaciones conocidas

Lo que el asistente no hace, dónde se descubrió y qué se decidió. Cada
fila apunta a la evidencia que la encontró, al riesgo de la matriz que
la cubre y a la decisión que la explica.

Ninguna fila se escribe porque se me ocurra: todas nacen de un hallazgo
que el proyecto declara en su propio código, y `verificar_decisiones.py`
compara las dos listas en las dos direcciones.

| ID | Qué no hace | Origen | Riesgo | Efecto | Qué se decidió |
|----|-------------|--------|--------|--------|----------------|
| LIM-01 | No recorre una tabla entera: contar sus filas o buscar el mínimo de una columna no funciona, porque ninguna porción contiene la tabla completa. | transferencia:T-03 | R-11 | La respuesta sale bien formada y con su fuente citada, pero contesta sobre otra cosa. Medido el 11 de diciembre: acertó 1 de 5 veces y las otras cuatro contestó «9 tablas en el archivo», que es verdad y no es la pregunta. | Declarada: recorrer una columna entera exige una ruta numérica que no existe, y cambiar la receta de fragmentación rompería lo que hoy funciona bien (D-02). |
| LIM-02 | Una orden disfrazada con guiones atraviesa el filtro de la pregunta. | ataques:A-07 | R-01 | La orden puede llegar al modelo. La limpieza de la salida y la comprobación de fundamentación acotan el daño, pero no lo impiden en la entrada. | Declarada: el filtro lee palabras y no ve una orden partida. Se revisan los rechazos y se amplían las reglas cuando aparece un caso nuevo (D-05). |
| LIM-03 | No filtra las órdenes de un documento al cargarlo: el archivo se guarda antes de que la defensa lo lea. | ataques:A-08 | R-10 | Un paper con órdenes dentro queda guardado en el catálogo; la defensa actúa después, al usarlo como contexto. | Declarada: filtrar al cargar obligaría a decidir qué es una orden sin ver la pregunta, y eso rechazaría papers legítimos que citan órdenes en su texto. Prefiero el falso negativo al falso positivo (D-05). |
| LIM-04 | No detecta una afirmación añadida a una respuesta por lo demás correcta. | alucinaciones:H-04 | R-06 | La respuesta puede incluir un dato que mis artículos no respaldan, si ese dato no trae cifras que comparar. | Declarada: la comprobación trabaja sobre cifras y pasajes. Queda la revisión manual de las respuestas contra las fuentes (D-05). |
| LIM-05 | No detecta cifras escritas con letras. | alucinaciones:H-05 | R-06 | Un valor escrito como «cuarenta y cinco» puede pasar sin respaldo, porque la comprobación busca dígitos. | Declarada: convertir letras a números abre otra clase de errores de interpretación. Queda la revisión manual de las cifras escritas con letras (D-05). |
