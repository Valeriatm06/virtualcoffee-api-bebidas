"""
Módulo principal de la aplicación FastAPI (VirtualCoffee).

Configura CORS e incluye los routers de la aplicación.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import bebidas_router

app = FastAPI(
    title="VirtualCoffee - API de Bebidas",
    version="1.0"
)

origins = [
    "http://localhost:4200",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(bebidas_router.router)
