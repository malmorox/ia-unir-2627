"""Modelos Pydantic y enums de empleados y contratos."""

from datetime import date
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, EmailStr, FiniteFloat, model_validator


class Cargo(StrEnum):
    DESARROLLADOR = "desarrollador"
    ANALISTA = "analista"
    MANAGER = "manager"
    SOPORTE = "soporte"


class TipoContrato(StrEnum):
    INDEFINIDO = "indefinido"
    TEMPORAL = "temporal"
    PRACTICAS = "prácticas"


class EmpleadoEntrada(BaseModel):
    """Datos que envía el cliente al crear o actualizar un empleado."""

    nombre: str
    email: EmailStr
    cargo: Cargo
    activo: bool = True


class Empleado(EmpleadoEntrada):
    id: int


class ContratoEntrada(BaseModel):
    """Datos que envía el cliente al registrar un contrato."""

    fecha_inicio: date
    fecha_fin: date | None = None
    # Infinito y NaN no existen en JSON: se guardarían como null.
    salario_anual: FiniteFloat
    tipo: TipoContrato

    @model_validator(mode="after")
    def comprobar_fecha_fin(self) -> Self:
        if self.tipo == TipoContrato.INDEFINIDO:
            if self.fecha_fin is not None:
                raise ValueError("Un contrato indefinido no admite fecha_fin")
        elif self.fecha_fin is None:
            raise ValueError(f"fecha_fin es obligatoria en un contrato de tipo {self.tipo}")
        return self


class Contrato(ContratoEntrada):
    id_contrato: int
    id_empleado: int
