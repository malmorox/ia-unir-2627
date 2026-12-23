# Reglas del proyecto

Se aplican al orquestador y a todos los subagentes.

## 1. Qué manda

Lo que diga el humano y, después, por este orden: `docs/enunciado.pdf`, `specs/spec.md` y `specs/plan.md`. Si el enunciado deja algo abierto, elige la opción más habitual y dilo, para que el humano pueda cambiarla.

## 2. Rúbrica

Cada criterio vale 2 puntos sobre 10.

| ID | Se cumple cuando |
|---|---|
| **C1** Modelo Empleado | Tiene `id`, `nombre`, `email`, `cargo` (enum) y `activo`. Rechaza un email inválido y un cargo fuera del enum |
| **C2** Modelo Contrato | Tiene `id_contrato`, `id_empleado`, `fecha_inicio`, `fecha_fin`, `salario_anual` y `tipo` (enum). Se asocia a un empleado existente |
| **C3** CRUD de empleados | Funcionan POST, GET lista, GET por id, PUT y DELETE. POST devuelve 201 y GET de un id inexistente, 404 |
| **C4** Endpoints de contratos | Funcionan POST y GET en `/empleados/{id}/contratos`, este último con el filtro `vencidos=true`, contra un empleado real |
| **C5** Pruebas | Hay al menos cuatro con pytest y `TestClient`: alta correcta, validación rechazada, listado con filtros y registro de contrato. Todas pasan |

El enunciado exige además que el listado de empleados filtre por `cargo` y por `activo`, que DELETE sea una baja lógica y que los datos se carguen de `empleados.json` al iniciar y se guarden tras cada cambio.

## 3. Alcance y permisos

- Se construye solo lo que piden el enunciado y la rúbrica. Los extras no están contemplados: no se incluyen ni se proponen.
- Ningún agente da por bueno su propio trabajo: lo comprueban `qa` y el `validador`.
- Instalar programas en el sistema, `git commit`, `git push` y crear el zip requieren permiso del humano.

## 4. Entorno y estructura

- Python 3.13 o 3.14 dentro de `.venv`. El Python del sistema es 3.15 y no sirve para esta entrega.
- FastAPI y Pydantic v2. Toda dependencia va en `requirements.txt` con su versión.
- Estructura del enunciado:

```text
main.py                  arranque de FastAPI y registro de routers
models.py                modelos Pydantic y enums
storage.py               carga y guardado en empleados.json
routers/empleados.py     endpoints de empleados
routers/contratos.py     endpoints de contratos
tests/test_empleados.py
tests/test_contratos.py
```

## 5. Código

- Nombres del dominio, mensajes de error y documentación en español.
- Anotaciones de tipo en todas las funciones.
- Las validaciones van en los modelos, el acceso al fichero en `storage.py` y los routers solo coordinan.
- La solución más sencilla que cumpla la especificación. Comentarios solo donde el motivo no se vea en el código.
- Consulta la documentación actual de una librería antes de usar una API de la que no estés seguro.

## 6. Pruebas

- Primero la prueba, que debe fallar por el motivo esperado. Después el código.
- Solo el `tester` modifica `tests/`. Nadie borra, salta ni relaja una prueba para que pase.
- Ninguna prueba toca el `empleados.json` real: cada una usa un fichero temporal y no depende de las demás.
- Las pruebas con fechas no pueden caducar: usa fechas relativas a hoy.

## 7. Evidencia

- Quien diga que algo funciona aporta el comando ejecutado y su salida real.
- Lo que no se ha podido comprobar se dice.

## 8. Entrega

- `actmod2_nombre_apellido.zip` con la carpeta del proyecto, `requirements.txt` y `README.md`.
- Sin `.venv`, `venv`, `__pycache__`, `.pytest_cache` ni datos personales reales en los ejemplos.
- `docs/enunciado.pdf` es material de la universidad: no se incluye en el zip ni se sube a un repositorio público.
