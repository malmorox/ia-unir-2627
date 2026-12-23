# Plan (Python 3.13 o 3.14 en `.venv`)

## Archivos

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Crea la app, carga los datos en `lifespan` y registra los routers |
| `models.py` | Enums `Cargo` y `TipoContrato` (`StrEnum`); datos de entrada y modelos `Empleado` y `Contrato` (`email: EmailStr`). En el modelo de entrada del contrato, `@model_validator(mode="after")` que lanza `ValueError` según `tipo` y `fecha_fin` |
| `storage.py` | `RUTA` (`empleados.json` junto al archivo), datos en memoria, `cargar()` y `guardar()` en UTF-8 |
| `routers/__init__.py`, `routers/empleados.py`, `routers/contratos.py` | Endpoints; solo coordinan modelos y almacenamiento |
| `tests/__init__.py`, `tests/conftest.py` | Permiten importar el proyecto al ejecutar `pytest`; fixture `client` |
| `tests/test_empleados.py`, `tests/test_contratos.py` | Pruebas |
| `requirements.txt`, `README.md` | Dependencias; instalación, arranque (`uvicorn main:app --reload`) y pruebas |

## Formato de `empleados.json`

```json
{"empleados": [{"id": 1, "nombre": "Ana Ejemplo", "email": "ana@example.com", "cargo": "analista", "activo": true}],
 "contratos": [{"id_contrato": 1, "id_empleado": 1, "fecha_inicio": "2025-01-01", "fecha_fin": null, "salario_anual": 30000.0, "tipo": "indefinido"}]}
```

## Aislamiento de las pruebas

- La fixture hace `monkeypatch.setattr(storage, "RUTA", tmp_path / "empleados.json")` y **después** `with TestClient(app) as client`, que ejecuta el `lifespan`.
- `storage` lee `RUTA` en cada llamada (no como valor por defecto de un parámetro) y `cargar()` reemplaza todos los datos en memoria, también si no hay fichero.
- Reinicio (CA-14): abrir un segundo `with TestClient(app)` sobre el mismo fichero.
- Fechas: `date.today()` más o menos `timedelta`.

## Dependencias (`requirements.txt`)

`fastapi`, `uvicorn`, `pydantic[email]` (2.x, trae `email-validator` 2 o superior), `pytest` y `httpx2` (lo usa `TestClient`). Las versiones exactas no se han podido confirmar al planificar: el `tester` instala en `.venv` y fija con `==` las que resuelva `pip` (`pip freeze`).

## Tareas

1. (`tester`) Crear `.venv`, instalar y escribir `requirements.txt`: CA-15.
2. (`tester`) `conftest.py` y pruebas de empleados (CA-01 a CA-08, CA-14) y de contratos (CA-09 a CA-13); deben fallar porque falta el código.
3. (`desarrollador`) `models.py`: CA-01, CA-02, CA-09, CA-11.
4. (`desarrollador`) `storage.py` y `main.py`: CA-14.
5. (`desarrollador`) `routers/empleados.py` (CA-01 a CA-08) y `routers/contratos.py` (CA-09, CA-10, CA-12, CA-13).
6. (`desarrollador`) `README.md` y `pytest` completo en verde: CA-15.

## Extra: interfaz web

| Archivo | Responsabilidad |
|---|---|
| `static/index.html` | Página única: filtros, lista y formulario de empleados, y contratos del empleado elegido |
| `static/styles.css` | Estilos |
| `static/app.js` | Llama a la API con `fetch`, pinta los datos con `textContent` (nunca `innerHTML`) y traduce los errores |
| `tests/test_web.py` | EX-01 y EX-02 |

- `main.py`, único cambio: `app.mount("/web", StaticFiles(directory=Path(__file__).parent / "static", html=True), name="web")`, con sus importaciones. Sin dependencias nuevas, tampoco para probar.
- `html=True` sirve `index.html` en `/web/`. El HTML enlaza CSS y JavaScript con rutas relativas; `app.js` llama a `/empleados` y quita el prefijo `Value error, ` de los mensajes. EX-03 a EX-05 los comprueba el humano en un navegador: ningún agente tiene uno.

7. (`tester`) `tests/test_web.py` (EX-01, EX-02); las de EX-01 deben fallar porque `/web/` no existe.
8. (`desarrollador`) `static/`, montaje en `main.py` y apartado del extra en `README.md`: EX-01 a EX-06.
