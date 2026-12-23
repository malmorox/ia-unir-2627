"""Endpoints de empleados.

Son `async` para que las peticiones se atiendan de una en una: así dos altas
simultáneas no reciben el mismo id ni escriben a la vez en el fichero.
"""

from fastapi import APIRouter, HTTPException, status

import storage
from models import Cargo, Empleado, EmpleadoEntrada

router = APIRouter(prefix="/empleados", tags=["empleados"])


def buscar_empleado(id: int) -> Empleado:
    for empleado in storage.datos.empleados:
        if empleado.id == id:
            return empleado
    raise HTTPException(status.HTTP_404_NOT_FOUND, f"No existe el empleado {id}")


def reemplazar_empleado(nuevo: Empleado) -> None:
    empleados = [
        nuevo if empleado.id == nuevo.id else empleado
        for empleado in storage.datos.empleados
    ]
    storage.guardar(empleados, storage.datos.contratos)


@router.post("", status_code=status.HTTP_201_CREATED)
async def crear_empleado(entrada: EmpleadoEntrada) -> Empleado:
    empleados = storage.datos.empleados
    nuevo_id = max((empleado.id for empleado in empleados), default=0) + 1
    empleado = Empleado(id=nuevo_id, **entrada.model_dump())
    storage.guardar([*empleados, empleado], storage.datos.contratos)
    return empleado


@router.get("")
async def listar_empleados(
    cargo: Cargo | None = None, activo: bool | None = None
) -> list[Empleado]:
    return [
        empleado
        for empleado in storage.datos.empleados
        if (cargo is None or empleado.cargo == cargo)
        and (activo is None or empleado.activo == activo)
    ]


@router.get("/{id}")
async def obtener_empleado(id: int) -> Empleado:
    return buscar_empleado(id)


@router.put("/{id}")
async def actualizar_empleado(id: int, entrada: EmpleadoEntrada) -> Empleado:
    buscar_empleado(id)
    empleado = Empleado(id=id, **entrada.model_dump())
    reemplazar_empleado(empleado)
    return empleado


@router.delete("/{id}")
async def dar_de_baja_empleado(id: int) -> Empleado:
    """Baja lógica: el empleado se conserva con `activo=false`."""
    empleado = buscar_empleado(id).model_copy(update={"activo": False})
    reemplazar_empleado(empleado)
    return empleado
