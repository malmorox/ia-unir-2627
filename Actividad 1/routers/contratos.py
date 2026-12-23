"""Endpoints de los contratos de un empleado.

Son `async` por el mismo motivo que los de empleados.
"""

from datetime import date

from fastapi import APIRouter, status

import storage
from models import Contrato, ContratoEntrada
from routers.empleados import buscar_empleado

router = APIRouter(prefix="/empleados/{id}/contratos", tags=["contratos"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def crear_contrato(id: int, entrada: ContratoEntrada) -> Contrato:
    buscar_empleado(id)
    contratos = storage.datos.contratos
    nuevo_id = max((contrato.id_contrato for contrato in contratos), default=0) + 1
    contrato = Contrato(id_contrato=nuevo_id, id_empleado=id, **entrada.model_dump())
    storage.guardar(storage.datos.empleados, [*contratos, contrato])
    return contrato


@router.get("")
async def listar_contratos(id: int, vencidos: bool = False) -> list[Contrato]:
    """Con `vencidos=true` solo devuelve los que terminaron antes de hoy."""
    buscar_empleado(id)
    hoy = date.today()
    return [
        contrato
        for contrato in storage.datos.contratos
        if contrato.id_empleado == id
        and (
            not vencidos
            or (contrato.fecha_fin is not None and contrato.fecha_fin < hoy)
        )
    ]
