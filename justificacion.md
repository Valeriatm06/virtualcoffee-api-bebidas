# Justificación de Análisis Estático - API de Bebidas (Python)

Este documento justifica el proceso de análisis y corrección de la API de Python, detallando cómo se utilizaron las herramientas `mypy`, `pylint` y `pytest-cov` para alcanzar una calificación de **10/10** en `pylint`, **100%** de cobertura en `pytest` y **0 errores** en `mypy`.

El proceso no fue lineal; fue un ciclo de TDD donde las herramientas de testing descubrieron regresiones introducidas durante la refactorización.

---

## § 1. ¿Qué advertencias se corrigieron?

Se corrigieron múltiples advertencias en un proceso de varios pasos:

### Paso 1: El Error Crítico de Tipos (MyPy)

La primera herramienta ejecutada fue `mypy`, que encontró un error crítico de seguridad de tipos.

* **Advertencia:** `[var-annotated] Need type annotation for "db_menu"`
* **Problema:** La "base de datos" (`db_menu = []`) no tenía tipo. Era una lista genérica, lo que permitía que (por error) se pudiera añadir un `string` o un `int` a una lista que solo debía contener objetos `Bebida`.
* **Corrección:** Se añadió la anotación de tipo explícita: `db_menu: List[Bebida] = []`.
* **Resultado:** `mypy app` reportó `Success: no issues found`.

### Paso 2: La Calificación de 2/10 (Pylint)

La ejecución inicial de `pylint app` arrojó una calificación muy baja (`2.00/10`). Las advertencias principales corregidas fueron:

* **Advertencias (Documentación):** `[C0114, C0115, C0116]` (Missing module/class/function docstring).
* **Corrección:** Se añadieron `"""docstrings"""` (documentación) al inicio de todos los módulos, clases (ej. `Bebida`) y funciones (ej. `get_menu`).
* **Justificación:** Esta fue la corrección más importante para la mantenibilidad.

* **Advertencias (Estilo/Orden):** `[C0411, C0412]` (wrong-import-order, ungrouped-imports).
* **Corrección:** Se reordenaron todas las sentencias `import` siguiendo la convención PEP 8 (Estándar, Terceros, Locales). Por ejemplo, `from fastapi.middleware.cors import CORSMiddleware` se agrupó correctamente con el resto de imports de `fastapi`.
* **Justificación:** Mejora drásticamente la legibilidad e identifica rápidamente las dependencias del archivo.

### Paso 3: Problema con Pytest

Este fue el paso más importante. Después de aplicar todas las correcciones de `pylint` para obtener el 10/10, se volvió a ejecutar la suite de pruebas (`pytest --cov=app`) y hubo un **fallo de regresión**.

* **El Problema:** Las pruebas fallaron (`2 failed, 10 passed`) y la cobertura bajó a `97%`.
* **Análisis del Fallo:** El test `test_get_bebida_por_nombre_devuelve_404_si_no_existe` falló con un error `fastapi.exceptions.ResponseValidationError: 'input': None`.
* **Causa Raíz:** Al refactorizar el código para `pylint` (limpiar y añadir docstrings), **se borró accidentalmente** la línea `raise HTTPException(status_code=404, detail="Bebida no encontrada")` al final de la función `get_bebida_por_nombre`.
* **Corrección:** Se reintrodujo la línea `raise HTTPException(...)` en su lugar correcto.
* **Justificación:** Este incidente demuestra perfectamente el valor del TDD. El *linter* (`pylint`) ayudó a limpiar el código, pero fueron las **pruebas unitarias (`pytest`) las que aseguraron que la limpieza no rompiera la lógica de negocio**. El `97%` de cobertura indicó exactamente qué línea de código (el manejo del 404) se rompió.

Tras esta corrección final, todos los reportes fueron exitosos: `12 passed`, `100% Coverage`, `Pylint 10/10`, y `MyPy Success`.

---

## § 2. ¿Qué reglas se desactivaron y por qué?

Aunque en este ejercicio se arregló *todo* manualmente para obtener el 10/10, en un entorno de producción real, se hubiera desactivado las siguientes reglas de "ruido" en un archivo `.pylintrc` para enfocarse en los errores lógicos:

* **Reglas Cosméticas (Whitespace):** `[C0303]` (Trailing whitespace) y `[C0304]` (Final newline missing).
    * **Por qué desactivarlas:** Son reglas puramente cosméticas. El IDE (como VS Code) debe configurarse para que arregle esto automáticamente al guardar. Es ineficiente que el *linter* genere ruido por esto.

* **Regla de Clases DTO: `[R0903]`** (Too few public methods).
    * **Por qué desactivarla:** Esta regla fallaba en la clase `Bebida` (en `bebida_schema.py`) porque `pylint` esperaba que tuviera métodos. Se debe desactivar porque `Bebida` es un **Schema de Pydantic (un DTO)**, no una clase de lógica. Su único propósito es definir la estructura y validación de los datos, no tener métodos públicos.