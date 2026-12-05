# Pruebas locales de recuperación y revisión estándar

Salida real de python -m pytest -q.

```text
.....................................................................s.. [ 29%]
s..s.................................................................... [ 59%]
........................................................................ [ 89%]
..........................                                               [100%]
============================== warnings summary ===============================
..\asistente_investigacion\.venv\Lib\site-packages\langsmith\_internal\_beta_decorator.py:92: 13 warnings
  D:\Proyectos\Curso_Skillnest_IA\asistente_investigacion\.venv\Lib\site-packages\langsmith\_internal\_beta_decorator.py:92: DeprecationWarning: 'asyncio.iscoroutinefunction' is deprecated and slated for removal in Python 3.16; use inspect.iscoroutinefunction() instead
    if asyncio.iscoroutinefunction(func):

..\asistente_investigacion\.venv\Lib\site-packages\chromadb\telemetry\opentelemetry\__init__.py:128
  D:\Proyectos\Curso_Skillnest_IA\asistente_investigacion\.venv\Lib\site-packages\chromadb\telemetry\opentelemetry\__init__.py:128: DeprecationWarning: 'asyncio.iscoroutinefunction' is deprecated and slated for removal in Python 3.16; use inspect.iscoroutinefunction() instead
    if asyncio.iscoroutinefunction(f):

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
239 passed, 3 skipped, 14 warnings in 32.72s
```

Código de salida: 0.
