"""
Define los Schemas (DTOs) de Pydantic para las bebidas.

Incluye las validaciones de datos para la API.
"""
from pydantic import BaseModel, Field, ConfigDict

class Bebida(BaseModel):
    """
    Schema (DTO) que representa una Bebida en el menú.
    Contiene las validaciones de datos.
    """
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str = Field(..., min_length=1)
    size: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
