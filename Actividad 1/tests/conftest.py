"""Fixtures comunes: cada prueba usa su propio empleados.json temporal."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def ruta(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    import storage

    fichero = tmp_path / "empleados.json"
    monkeypatch.setattr(storage, "RUTA", fichero)
    return fichero


@pytest.fixture
def client(ruta: Path) -> Iterator[TestClient]:
    from main import app

    # El "with" ejecuta el lifespan, que carga el fichero temporal.
    with TestClient(app) as cliente:
        yield cliente
