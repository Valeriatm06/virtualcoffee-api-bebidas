"""
Router (Controlador) para gestionar las operaciones del menú de bebidas.

Define los endpoints para GET, POST, y GET por nombre.
"""
from typing import List

from fastapi import APIRouter, status, HTTPException

from app.schemas.bebida_schema import Bebida

router = APIRouter(
    prefix="/menu",
    tags=["Bebidas"]
)

db_menu: List[Bebida] = []

@router.get("/", response_model=List[Bebida])
async def get_menu():
    """Devuelve la lista completa de bebidas en el menú"""
    return db_menu


@router.post("/",
             response_model=Bebida,
             status_code=status.HTTP_201_CREATED)
async def create_bebida(bebida_in: Bebida):
    """
    Agrega una nueva bebida al menú
    """
    db_menu.append(bebida_in)
    return bebida_in

@router.get("/{name}", response_model=Bebida)
async def get_bebida_por_nombre(name: str):
    """
    Busca una bebida por su nombre y la devuelve
    """
    for bebida in db_menu:
        if bebida.name.lower() == name.lower():
            return bebida
        raise HTTPException(status_code=404, detail="Bebida no encontrada")

    raise HTTPException(status_code=404, detail="Bebida no encontrada")
