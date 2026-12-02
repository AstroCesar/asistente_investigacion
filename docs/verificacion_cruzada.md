# Verificación cruzada del despliegue

Estado: pendiente de la prueba con un colega. El ensayo local de Compose pasó 7 de 7, pero eso no reemplaza un clon y una revisión hechos por otra persona.

Revisor: pendiente
Repositorio revisado: asistente_investigacion, rama main
Fecha: pendiente
Se seguirá únicamente: README.md

## Ensayo local previo

El 2 de diciembre de 2026 exporté los archivos preparados para la entrega a otra carpeta, sin `.env` ni entorno virtual. Desde esa copia, `python verificar_stack.py` dio 7 de 7: dos servicios sanos, respuesta citada, 16 casos HTTP y apagado limpio. Es una prueba local; no es un clon de Git ni la verificación de un colega.

## Resultado por criterio

- VC-1 (clon limpio): PENDIENTE. Anotar el comando de clonación, construcción y salida observada.
- VC-2 (configuración documentada): PENDIENTE. Comprobar `.env.example` y las instrucciones del README.
- VC-3 (arranque con un comando): PENDIENTE. Anotar el comando de Compose y su salida.
- VC-4 (servicios sanos y alcanzables): PENDIENTE. Registrar `docker compose ps` y las respuestas de ambos servicios.
- VC-5 (comportamiento verificable): PENDIENTE. Ejecutar la tabla de 16 casos contra la API del clon.
- VC-6 (sin secretos y apagado limpio): PENDIENTE. Registrar el escaneo de ambas imágenes y la salida tras `docker compose down`.

## Hallazgos y decisiones

Todavía no hay hallazgos de un revisor. Cuando aparezca uno, primero se anota el comando y lo que ocurrió. Después se registra la decisión del autor como aceptado, rechazado o aplazado, con el motivo. No se corrige mientras el revisor está haciendo la prueba.
