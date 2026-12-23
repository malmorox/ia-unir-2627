# Especificación: directorio de empleados y contratos

API REST con FastAPI que gestiona empleados y sus contratos, persistidos en `empleados.json`.

## 1. Modelos

### Empleado

| Campo | Tipo | Validación |
|---|---|---|
| `id` | entero | Lo asigna la API |
| `nombre` | texto | Obligatorio |
| `email` | texto | Obligatorio, formato de email válido |
| `cargo` | enum | Obligatorio: `desarrollador`, `analista`, `manager`, `soporte` |
| `activo` | booleano | Por defecto `true` |

### Contrato

| Campo | Tipo | Validación |
|---|---|---|
| `id_contrato` | entero | Lo asigna la API |
| `id_empleado` | entero | El `{id}` de la ruta; el empleado debe existir |
| `fecha_inicio` | fecha `AAAA-MM-DD` | Obligatoria |
| `fecha_fin` | fecha o `null` | Obligatoria en `temporal` y `prácticas`; en `indefinido` no se admite fecha: queda `null` y nunca vence |
| `salario_anual` | `float` | Obligatorio |
| `tipo` | enum | Obligatorio: `indefinido`, `temporal`, `prácticas` |

## 2. Endpoints

| Ruta | Respuesta correcta | Errores |
|---|---|---|
| `POST /empleados` | 201, empleado creado | 422 datos inválidos |
| `GET /empleados?cargo=&activo=` | 200, lista de empleados | 422 filtro inválido |
| `GET /empleados/{id}` | 200, empleado | 404 no existe |
| `PUT /empleados/{id}` | 200, empleado actualizado | 404 no existe; 422 datos inválidos |
| `DELETE /empleados/{id}` | 200, empleado con `activo=false` | 404 no existe |
| `POST /empleados/{id}/contratos` | 201, contrato creado | 404 no existe el empleado; 422 datos inválidos |
| `GET /empleados/{id}/contratos?vencidos=` | 200, lista de contratos | 404 no existe el empleado |

## 3. Criterios de aceptación

- **CA-01** (C1, C3, C5) Dado un directorio vacío, cuando se hace POST con nombre, email y cargo válidos, entonces responde 201 con todos los campos de Empleado y `activo=true`.
- **CA-02** (C1, C5) Dado un alta con email inválido o cargo fuera del enum, cuando se hace POST, entonces responde 422 y no se guarda nada.
- **CA-03** (C3) Dados varios empleados, cuando se pide `GET /empleados`, entonces responde 200 con todos, activos e inactivos.
- **CA-04** (C3, C5) Dados empleados de distintos cargos, cuando se filtra con `cargo=analista`, entonces solo devuelve analistas.
- **CA-05** (C3, C5) Dados empleados activos e inactivos, cuando se filtra con `activo=true` o `activo=false`, entonces solo devuelve los de ese estado.
- **CA-06** (C3) Dado un empleado, cuando se pide su id, entonces responde 200 con sus datos, y con un id inexistente responde 404.
- **CA-07** (C3) Dado un empleado, cuando se hace PUT con datos nuevos, entonces responde 200 y un GET los refleja; con un id inexistente responde 404.
- **CA-08** (C3) Dado un empleado, cuando se hace DELETE, entonces responde 200 y sigue existiendo con `activo=false`; con un id inexistente responde 404.
- **CA-09** (C2, C4, C5) Dado un empleado existente, cuando se hace POST de un contrato temporal o de prácticas con `fecha_fin`, o indefinido sin ella, entonces responde 201 con todos los campos de Contrato y su `id_empleado`.
- **CA-10** (C2, C4) Dado un id de empleado inexistente, cuando se hace POST o GET de contratos, entonces responde 404 y no se guarda nada.
- **CA-11** (C2) Dado un empleado existente, cuando se registra un contrato con `tipo` fuera del enum, temporal o de prácticas sin `fecha_fin` (o `null`), o indefinido con fecha, entonces responde 422 y no se guarda.
- **CA-12** (C4) Dados contratos de dos empleados, cuando se piden los de uno sin filtro, entonces responde 200 solo con los suyos.
- **CA-13** (C4) Dados contratos temporales con fin ayer y mañana y uno indefinido, cuando se piden con `vencidos=true`, entonces solo devuelve el que terminó ayer.
- **CA-14** (C3, C4) Dados altas, cambios, bajas y contratos, cuando se reinicia la API, entonces se cargan de `empleados.json` tal como quedaron.
- **CA-15** (C5) Dado el proyecto instalado, cuando se ejecuta `pytest`, entonces pasan al menos cuatro pruebas con `TestClient` (alta, validación, filtros y contrato) sin tocar el `empleados.json` real.

## 4. Supuestos

- Los ids son enteros consecutivos que empiezan en 1; si el cliente envía `id`, `id_contrato` o `id_empleado` en el cuerpo, se ignora.
- PUT sustituye todos los campos con el mismo cuerpo que el alta; si se omite `activo`, queda en `true`.
- Los filtros `cargo` y `activo` son opcionales y, si se usan juntos, se cumplen los dos.
- Un contrato está vencido si `fecha_fin` es anterior a hoy; el que termina hoy sigue vigente.
- Sin `vencidos`, o con `vencidos=false`, se devuelven todos los contratos.
- El POST de contrato devuelve 201 y se admite también para un empleado dado de baja.
- No hay más validaciones que las de las tablas: se aceptan textos vacíos, emails repetidos, salarios negativos y fechas invertidas.
- Los errores usan el formato por defecto de FastAPI (`detail`), con mensajes propios en español.
- Si `empleados.json` no existe, se arranca sin datos y se crea con el primer cambio.

## Extra: interfaz web (pedido por el humano, fuera del enunciado)

Web sencilla en HTML, CSS y JavaScript, sin frameworks, CDN ni compilación, servida en `/web/`, que usa los endpoints de la sección 2.
No añade ni cambia endpoints, modelos ni almacenamiento, así que no permite editar ni borrar contratos. Los `EX` no puntúan en la rúbrica.

- **EX-01** (pytest) Dada la API arrancada, cuando se pide `/web/`, entonces responden 200 la página, su CSS y su JavaScript, y no cargan nada externo.
- **EX-02** (pytest) Dada la web montada, cuando se usa la API, entonces no ha cambiado: pasan las pruebas anteriores, `GET /` sigue dando 404 y OpenAPI tiene las mismas rutas.
- **EX-03** (navegador) Dada la web, cuando se lista, se filtra por cargo o activo, se da de alta, se edita (incluido `activo`) o se da de baja un empleado, entonces la lista refleja el resultado.
- **EX-04** (navegador) Dado un empleado, cuando se abren sus contratos, entonces se listan, filtran por vencidos y registran; en `indefinido` `fecha_fin` se oculta y no se envía, y en los otros tipos es obligatoria.
- **EX-05** (navegador) Dada una respuesta 422 o 404, cuando la web la recibe, entonces muestra en español qué ha fallado y, si es un campo, cuál.
- **EX-06** (lectura) Dado el `README.md`, cuando se lee, entonces un apartado propio dice que la web es un extra que no pide el enunciado, qué permite hacer y cómo se abre.

Supuestos del extra:

- Los "usuarios" que se gestionan son los empleados; no hay cuentas ni inicio de sesión.
- Alta y edición comparten formulario, con `activo` marcado por defecto; un empleado de baja se reactiva editándolo.
- El formulario marca como obligatorios los campos obligatorios de las tablas y no añade otras validaciones.
- En los 422 la web usa una frase propia en español por campo, porque Pydantic responde en inglés; los mensajes de la API que ya están en español se muestran tal cual.
