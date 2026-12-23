"""Arranque de la API: directorio de empleados y contratos."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import storage
from routers import contratos, empleados


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    storage.cargar()
    yield


app = FastAPI(title="Directorio de empleados y contratos", lifespan=lifespan)
app.include_router(empleados.router)
app.include_router(contratos.router)
app.mount(
    "/web",
    StaticFiles(directory=Path(__file__).parent / "static", html=True),
    name="web",
)
