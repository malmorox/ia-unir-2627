"""Pruebas de los endpoints de empleados."""

import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient


def datos_empleado(**cambios: Any) -> dict[str, Any]:
    return {
        "nombre": "Ana Ejemplo",
        "email": "ana@example.com",
        "cargo": "analista",
        **cambios,
    }


def crear_empleado(client: TestClient, **cambios: Any) -> dict[str, Any]:
    respuesta = client.post("/empleados", json=datos_empleado(**cambios))
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def por_id(empleados: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(empleados, key=lambda empleado: empleado["id"])


def empleados_guardados(ruta: Path) -> list[dict[str, Any]]:
    if not ruta.exists():
        return []
    return json.loads(ruta.read_text(encoding="utf-8"))["empleados"]


def test_alta_correcta(client: TestClient, ruta: Path) -> None:
    """CA-01."""
    respuesta = client.post("/empleados", json=datos_empleado())

    assert respuesta.status_code == 201
    empleado = respuesta.json()
    assert isinstance(empleado["id"], int)
    assert empleado == {"id": empleado["id"], **datos_empleado(), "activo": True}
    assert empleados_guardados(ruta) == [empleado]


@pytest.mark.parametrize(
    "cambios",
    [{"email": "no-es-un-email"}, {"cargo": "becario"}],
    ids=["email_invalido", "cargo_fuera_del_enum"],
)
def test_alta_rechazada(
    client: TestClient, ruta: Path, cambios: dict[str, str]
) -> None:
    """CA-02."""
    respuesta = client.post("/empleados", json=datos_empleado(**cambios))

    assert respuesta.status_code == 422
    assert client.get("/empleados").json() == []
    assert empleados_guardados(ruta) == []


def test_listado_incluye_activos_e_inactivos(client: TestClient) -> None:
    """CA-03."""
    activo = crear_empleado(client)
    inactivo = crear_empleado(client, email="luis@example.com", activo=False)

    respuesta = client.get("/empleados")

    assert respuesta.status_code == 200
    assert por_id(respuesta.json()) == por_id([activo, inactivo])


def test_filtro_por_cargo(client: TestClient) -> None:
    """CA-04."""
    analista = crear_empleado(client)
    crear_empleado(client, email="luis@example.com", cargo="soporte")

    respuesta = client.get("/empleados", params={"cargo": "analista"})

    assert respuesta.status_code == 200
    assert respuesta.json() == [analista]


@pytest.mark.parametrize("activo", [True, False])
def test_filtro_por_activo(client: TestClient, activo: bool) -> None:
    """CA-05."""
    empleados = {
        True: crear_empleado(client),
        False: crear_empleado(client, email="luis@example.com", activo=False),
    }

    respuesta = client.get("/empleados", params={"activo": str(activo).lower()})

    assert respuesta.status_code == 200
    assert respuesta.json() == [empleados[activo]]


def test_detalle(client: TestClient) -> None:
    """CA-06."""
    empleado = crear_empleado(client)

    respuesta = client.get(f"/empleados/{empleado['id']}")

    assert respuesta.status_code == 200
    assert respuesta.json() == empleado
    assert client.get("/empleados/999").status_code == 404


def test_actualizacion(client: TestClient, ruta: Path) -> None:
    """CA-07."""
    empleado = crear_empleado(client)
    nuevos = datos_empleado(
        nombre="Ana Cambiada",
        email="ana.cambiada@example.com",
        cargo="manager",
        activo=False,
    )
    esperado = {"id": empleado["id"], **nuevos}

    respuesta = client.put(f"/empleados/{empleado['id']}", json=nuevos)

    assert respuesta.status_code == 200
    assert respuesta.json() == esperado
    assert client.get(f"/empleados/{empleado['id']}").json() == esperado
    assert empleados_guardados(ruta) == [esperado]
    assert client.put("/empleados/999", json=nuevos).status_code == 404


def test_baja_logica(client: TestClient, ruta: Path) -> None:
    """CA-08."""
    empleado = crear_empleado(client)
    de_baja = {**empleado, "activo": False}

    respuesta = client.delete(f"/empleados/{empleado['id']}")

    assert respuesta.status_code == 200
    assert respuesta.json() == de_baja
    assert client.get(f"/empleados/{empleado['id']}").json() == de_baja
    assert empleados_guardados(ruta) == [de_baja]
    assert client.delete("/empleados/999").status_code == 404


def test_los_datos_se_conservan_al_reiniciar(client: TestClient) -> None:
    """CA-14: altas, cambios, bajas y contratos sobreviven a un reinicio."""
    ana = crear_empleado(client)
    luis = crear_empleado(client, email="luis@example.com")
    cambio = client.put(
        f"/empleados/{ana['id']}", json=datos_empleado(cargo="manager")
    )
    assert cambio.status_code == 200
    assert client.delete(f"/empleados/{luis['id']}").status_code == 200
    contrato = client.post(
        f"/empleados/{ana['id']}/contratos",
        json={
            "fecha_inicio": "2025-01-01",
            "salario_anual": 30000.0,
            "tipo": "indefinido",
        },
    )
    assert contrato.status_code == 201

    with TestClient(client.app) as reiniciado:
        assert por_id(reiniciado.get("/empleados").json()) == por_id(
            [cambio.json(), {**luis, "activo": False}]
        )
        assert reiniciado.get(f"/empleados/{ana['id']}/contratos").json() == [
            contrato.json()
        ]


def test_carga_el_fichero_al_iniciar(ruta: Path) -> None:
    """CA-14: lo que ya hay en empleados.json está disponible al arrancar."""
    from main import app

    empleado = {"id": 1, **datos_empleado(), "activo": True}
    contrato = {
        "id_contrato": 1,
        "id_empleado": 1,
        "fecha_inicio": "2025-01-01",
        "fecha_fin": None,
        "salario_anual": 30000.0,
        "tipo": "indefinido",
    }
    ruta.write_text(
        json.dumps({"empleados": [empleado], "contratos": [contrato]}),
        encoding="utf-8",
    )

    with TestClient(app) as client:
        assert client.get("/empleados").json() == [empleado]
        assert client.get("/empleados/1/contratos").json() == [contrato]
