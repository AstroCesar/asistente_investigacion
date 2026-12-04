# Verificadores locales del cierre B41

Salidas obtenidas después de completar las notas manuales del registro. Los verificadores anteriores de Dockerfiles y secretos están resumidos en la revisión; estas salidas no son una lectura humana del registro.

## verificar_registro.py

```text
PASA  REG-1 estructura del registro -> zona automática y tres secciones manuales
PASA  REG-2 secciones manuales escritas -> las tres secciones están escritas
PASA  REG-3 commit vigente -> 50dc619 sigue siendo el código actual
PASA  REG-4 cifras y ejecución completa -> 14 de 14; 201 pruebas pasan, 3 omitidas
PASA  REG-5 respaldos declarados -> no se declaró ningún respaldo en esta ejecución
PASA  REG-6 sin secretos -> ningún valor con forma de secreto; .env y sus variantes no están versionados

6 de 6 comprobaciones cumplidas
```

Código de salida: 0.

## verificar_entrega.py

```text
PASA  ENT-1 composición -> servicios ['api', 'interfaz'] con imágenes versionadas y depends_on
PASA  ENT-2 secciones del README -> están las seis secciones
PASA  ENT-3 variables explicadas -> explica ['API_KEY', 'MODEL_NAME', 'ENTORNO', 'MODELO', 'PERMITIR_RESPALDO', 'RAG_CATALOGO']
PASA  ENT-4 archivos citados -> existen 22 archivos de la entrega y citados
PASA  ENT-5 puertos documentados -> direcciones publicadas con puertos ['8000', '8080']
PASA  ENT-6 verificación cruzada -> seis criterios y 5 hallazgo(s)
PASA  ENT-7 secretos fuera de las imágenes -> 2 imágenes: 5 de 5 cada una

7 de 7 comprobaciones cumplidas
```

Código de salida: 0.
