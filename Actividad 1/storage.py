"""Datos en memoria y su carga y guardado en empleados.json."""

from pathlib import Path

from pydantic import BaseModel

from models import Contrato, Empleado

RUTA = Path(__file__).parent / "empleados.json"


class Datos(BaseModel):
    empleados: list[Empleado] = []
    contratos: list[Contrato] = []


datos = Datos()


def cargar() -> None:
    """Reemplaza los datos en memoria por los del fichero, si existe."""
    global datos
    if RUTA.exists():
        datos = Datos.model_validate_json(RUTA.read_text(encoding="utf-8"))
    else:
        datos = Datos()


def guardar(empleados: list[Empleado], contratos: list[Contrato]) -> None:
    """Escribe los datos nuevos y, solo si no falla, reemplaza los de memoria."""
    global datos
    nuevos = Datos(empleados=empleados, contratos=contratos)
    RUTA.write_text(nuevos.model_dump_json(indent=2), encoding="utf-8")
    datos = nuevos
