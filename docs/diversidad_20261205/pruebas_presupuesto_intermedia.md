# Pruebas locales de recuperación y revisión estándar

Salida real de python -m pytest -q.

```text
.....................................................................s.. [ 29%]
s..s.................................................F.................. [ 59%]
........................................................................ [ 89%]
..........................                                               [100%]
================================== FAILURES ===================================
__ test_prioridad_redistribuye_sin_eliminar_fuentes_ni_aumentar_presupuesto ___

    def test_prioridad_redistribuye_sin_eliminar_fuentes_ni_aumentar_presupuesto():
        cupos = presupuestos(['a', 'b', 'c', 'd'], 5, {'a', 'inventado'})
>       assert cupos == {'a': 11, 'b': 3, 'c': 3, 'd': 3}
E       AssertionError: assert {'a': 10, 'b'...c': 3, 'd': 3} == {'a': 11, 'b'...c': 3, 'd': 3}
E
E         Omitting 2 identical items, use -vv to show
E         Differing items:
E         {'b': 4} != {'b': 3}
E         {'a': 10} != {'a': 11}
E         Use -v to get more diff

tests\test_diversidad_recuperacion.py:57: AssertionError
============================== warnings summary ===============================
..\asistente_investigacion\.venv\Lib\site-packages\langsmith\_internal\_beta_decorator.py:92: 13 warnings
  D:\Proyectos\Curso_Skillnest_IA\asistente_investigacion\.venv\Lib\site-packages\langsmith\_internal\_beta_decorator.py:92: DeprecationWarning: 'asyncio.iscoroutinefunction' is deprecated and slated for removal in Python 3.16; use inspect.iscoroutinefunction() instead
    if asyncio.iscoroutinefunction(func):

..\asistente_investigacion\.venv\Lib\site-packages\chromadb\telemetry\opentelemetry\__init__.py:128
  D:\Proyectos\Curso_Skillnest_IA\asistente_investigacion\.venv\Lib\site-packages\chromadb\telemetry\opentelemetry\__init__.py:128: DeprecationWarning: 'asyncio.iscoroutinefunction' is deprecated and slated for removal in Python 3.16; use inspect.iscoroutinefunction() instead
    if asyncio.iscoroutinefunction(f):

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ===========================
FAILED tests/test_diversidad_recuperacion.py::test_prioridad_redistribuye_sin_eliminar_fuentes_ni_aumentar_presupuesto
1 failed, 238 passed, 3 skipped, 14 warnings in 37.54s
```

Código de salida: 1.
