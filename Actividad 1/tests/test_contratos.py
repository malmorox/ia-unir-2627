"""Pruebas de los endpoints de contratos.

Las fechas son relativas a hoy para que las pruebas no caduquen.
"""

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

HOY = date.today()
AYER = (HOY - timedelta(days=1)).isoformat()
MANANA = (HOY + timedelta(days=1)).isoformat()
INICIO = (HOY - timedelta(days=365)).isoformat()


def datos_contrato(**cambios: Any) -> dict[str, Any]:
    return {
        "fecha_inicio": INICIO,
        "fecha_fin": MANANA,
        "salario_anual": 30000.0,
        "tipo": "temporal",
        **cambios,
    }


def crear_empleado(client: TestClient, email: str = "ana@example.com") -> int:
    respuesta = client.post(
        "/empleados",
        json={"nombre": "Ana Ejemplo", "email": email, "cargo": "analista"},
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()["id"]


def crear_contrato(
    client: TestClient, id_empleado: int, **cambios: Any
) -> dict[str, Any]:
    respuesta = client.post(
        f"/empleados/{id_empleado}/contratos", json=datos_contrato(**cambios)
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def contratos_guardados(ruta: Path) -> list[dict[str, Any]]:
    if not ruta.exists():
        return []
    return json.loads(ruta.read_text(encoding="utf-8"))["contratos"]


@pytest.mark.parametrize(
    "datos",
    [
        datos_contrato(tipo="temporal"),
        datos_contrato(tipo="prácticas"),
        datos_contrato(tipo="indefinido", fecha_fin=None),
        {"fecha_inicio": INICIO, "salario_anual": 30000.0, "tipo": "indefinido"},
    ],
    ids=["temporal", "practicas", "indefinido_null", "indefinido_sin_fecha_fin"],
)
def test_registro_de_contrato(
    client: TestClient, ruta: Path, datos: dict[str, Any]
) -> None:
    """CA-09."""
    id_empleado = crear_empleado(client)

    respuesta = client.post(f"/empleados/{id_empleado}/contratos", json=datos)

    assert respuesta.status_code == 201
    contrato = respuesta.json()
    assert isinstance(contrato["id_contrato"], int)
    assert contrato == {
        "id_contrato": contrato["id_contrato"],
        "id_empleado": id_empleado,
        "fecha_fin": None,
        **datos,
    }
    assert contratos_guardados(ruta) == [contrato]


def test_empleado_inexistente(client: TestClient, ruta: Path) -> None:
    """CA-10."""
    alta = client.post("/empleados/999/contratos", json=datos_contrato())

    assert alta.status_code == 404
    assert client.get("/empleados/999/contratos").status_code == 404
    assert contratos_guardados(ruta) == []


@pytest.mark.parametrize(
    "datos",
    [
        datos_contrato(tipo="becario"),
        datos_contrato(tipo="temporal", fecha_fin=None),
        datos_contrato(tipo="prácticas", fecha_fin=None),
        {"fecha_inicio": INICIO, "salario_anual": 30000.0, "tipo": "temporal"},
        {"fecha_inicio": INICIO, "salario_anual": 30000.0, "tipo": "prácticas"},
        datos_contrato(tipo="indefinido", fecha_fin=MANANA),
    ],
    ids=[
        "tipo_fuera_del_enum",
        "temporal_null",
        "practicas_null",
        "temporal_sin_fecha_fin",
        "practicas_sin_fecha_fin",
        "indefinido_con_fecha_fin",
    ],
)
def test_contrato_rechazado(
    client: TestClient, ruta: Path, datos: dict[str, Any]
) -> None:
    """CA-11."""
    id_empleado = crear_empleado(client)

    respuesta = client.post(f"/empleados/{id_empleado}/contratos", json=datos)

    assert respuesta.status_code == 422
    assert client.get(f"/empleados/{id_empleado}/contratos").json() == []
    assert contratos_guardados(ruta) == []


def test_listado_solo_con_los_contratos_del_empleado(client: TestClient) -> None:
    """CA-12."""
    ana = crear_empleado(client)
    luis = crear_empleado(client, "luis@example.com")
    de_ana = crear_contrato(client, ana)
    crear_contrato(client, luis)

    respuesta = client.get(f"/empleados/{ana}/contratos")

    assert respuesta.status_code == 200
    assert respuesta.json() == [de_ana]


def test_filtro_vencidos(client: TestClient) -> None:
    """CA-13."""
    id_empleado = crear_empleado(client)
    vencido = crear_contrato(client, id_empleado, fecha_fin=AYER)
    crear_contrato(client, id_empleado, fecha_fin=MANANA)
    crear_contrato(client, id_empleado, tipo="indefinido", fecha_fin=None)

    respuesta = client.get(
        f"/empleados/{id_empleado}/contratos", params={"vencidos": "true"}
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == [vencido]
