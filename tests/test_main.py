import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.schemas.bebida_schema import Bebida
from app.routers.bebidas_router import db_menu

@pytest.fixture(autouse=True)
def limpiar_db_antes_de_cada_prueba():
    """
    Esta "fixture" se ejecuta automáticamente (autouse=True)
    ANTES de CADA prueba. Su trabajo es limpiar la BD.
    """
    db_menu.clear()
    yield

@pytest.mark.anyio(backend='asyncio')
async def test_get_menu_devuelve_lista_vacia():
    """
    Prueba que el endpoint /menu responde con 200 OK 
    y una lista vacía cuando se inicia.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/menu/")
    
    assert response.status_code == 200
    assert response.json() == [] # Ahora la BD estará limpia

@pytest.mark.anyio(backend='asyncio')
async def test_post_menu_crea_nueva_bebida():
    """
    Prueba que el endpoint POST /menu crea una nueva bebida
    y devuelve 201 (Creado) con el objeto de la bebida.
    """
    nueva_bebida = {
        "id": 1,
        "name": "Latte",
        "size": "Grande",
        "price": 4.50
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/menu/", json=nueva_bebida)
    
    assert response.status_code == 201
    assert response.json() == nueva_bebida

@pytest.mark.anyio(backend='asyncio')
async def test_post_menu_nombre_vacio_falla():
    """
    Prueba que el endpoint POST /menu falla con 422
    si el campo 'name' está vacío.
    """
    bebida_invalida = {
        "id": 2,
        "name": "",  
        "size": "Mediano",
        "price": 3.00
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/menu/", json=bebida_invalida)
    
    assert response.status_code == 422

@pytest.mark.anyio(backend='asyncio')
async def test_post_menu_precio_negativo_falla():
    """
    Prueba que el endpoint POST /menu falla con 422
    si el campo 'price' es negativo.
    """
    bebida_invalida = {
        "id": 3,
        "name": "Mocha",
        "size": "Pequeño",
        "price": -1.00  
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/menu/", json=bebida_invalida)
    
    assert response.status_code == 422

@pytest.mark.anyio(backend='asyncio')
async def test_get_bebida_por_nombre_devuelve_404_si_no_existe():
    """
    Prueba que GET /menu/{name} devuelve 404 si la bebida no está en la BD.
    """
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/menu/Cafe Inexistente")
    
    assert response.status_code == 404


@pytest.mark.anyio(backend='asyncio')
async def test_get_bebida_por_nombre_devuelve_bebida_existente():
    """
    Prueba que GET /menu/{name} devuelve la bebida correcta si existe.
    """
    bebida_prueba = Bebida(id=99, name="Americano", size="Mediano", price=2.50)

    db_menu.append(bebida_prueba) 

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.get("/menu/Americano")
    
    assert response.status_code == 200
    assert response.json() == bebida_prueba.model_dump()