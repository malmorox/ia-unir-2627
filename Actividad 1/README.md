# Directorio de empleados y contratos

API REST con FastAPI para gestionar empleados y sus contratos. Los datos se cargan de `empleados.json` al arrancar y se guardan tras cada cambio. Si el fichero no existe, la API empieza sin datos y lo crea con el primer cambio.

Código en GitHub: <https://github.com/malmorox/ia-unir-2627/tree/main/Actividad%201>

## Requisitos

Python 3.13 o 3.14.

## Instalación

Desde la carpeta del proyecto:

```bash
python3.14 -m venv .venv
source .venv/bin/activate      # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Con Python 3.13, usa `python3.13` en la primera línea. En Windows, `py -3.14` o `py -3.13`.

## Arranque

```bash
uvicorn main:app --reload
```

La API queda en <http://127.0.0.1:8000> y la documentación interactiva en <http://127.0.0.1:8000/docs>.

![Documentación interactiva de la API con todos los endpoints](resources/api-docs.png)

## Endpoints

| Método y ruta | Qué hace |
|---|---|
| `POST /empleados` | Crea un empleado |
| `GET /empleados` | Lista los empleados; filtros opcionales `cargo` y `activo` |
| `GET /empleados/{id}` | Devuelve un empleado |
| `PUT /empleados/{id}` | Sustituye los datos de un empleado |
| `DELETE /empleados/{id}` | Baja lógica: lo deja con `activo=false` |
| `POST /empleados/{id}/contratos` | Registra un contrato del empleado |
| `GET /empleados/{id}/contratos` | Lista sus contratos; con `vencidos=true`, solo los ya terminados |

- `cargo`: `desarrollador`, `analista`, `manager` o `soporte`.
- `tipo` de contrato: `indefinido`, `temporal` o `prácticas`. `fecha_fin` es obligatoria en `temporal` y `prácticas`, y no se admite en `indefinido`.

Ejemplo de cuerpo para crear un empleado:

```json
{"nombre": "Ana Ejemplo", "email": "ana@example.com", "cargo": "analista"}
```

Y para registrar un contrato:

```json
{"fecha_inicio": "2025-01-01", "fecha_fin": "2025-12-31", "salario_anual": 30000, "tipo": "temporal"}
```

## Pruebas

```bash
pytest
```

Usan un fichero temporal, así que no modifican `empleados.json`.

## Desarrollo con subagentes

El proyecto se ha desarrollado con Claude Code y cinco subagentes. La conversación principal actúa de orquestador: los lanza uno detrás de otro y pide aprobación humana de la especificación antes de seguir.

| Orden | Subagente | Qué hace |
|---|---|---|
| 1 | [`planificador`](.claude/agents/planificador.md) | Convierte el enunciado en especificación y plan |
| 2 | [`tester`](.claude/agents/tester.md) | Escribe las pruebas antes que el código |
| 3 | [`desarrollador`](.claude/agents/desarrollador.md) | Escribe el código que hace pasar las pruebas |
| 4 | [`qa`](.claude/agents/qa.md) | Ejecuta la API e intenta romperla |
| 5 | [`validador`](.claude/agents/validador.md) | Comprueba que se cumplen el enunciado y la rúbrica |

- [`AGENTS.md`](AGENTS.md): instrucciones del orquestador.
- [`RULES.md`](RULES.md): reglas comunes a todos los agentes.
- [`specs/`](specs/): especificación y plan resultantes.

## Extra: interfaz web

**No la pide el enunciado**: es un añadido voluntario. Es una página sencilla en HTML, CSS y JavaScript (carpeta `static/`) que usa los endpoints anteriores, sin cambiarlos ni instalar nada más.

Con la API arrancada, se abre en <http://127.0.0.1:8000/web/>.

![Interfaz web con la lista de empleados, el formulario de alta y los contratos de un empleado](resources/web.png)

Permite:
- ver los empleados y filtrarlos por cargo y estado;
- crear, editar y dar de baja empleados, y reactivarlos editándolos;
- ver los contratos de un empleado, filtrar los vencidos y registrar otros nuevos.

Los contratos no se pueden editar ni borrar, porque la API no tiene endpoints para ello.
