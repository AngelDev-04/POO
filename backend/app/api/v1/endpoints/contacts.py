"""
Endpoints de contacto
PRINCIPIO SOLID: Interface Segregation - Endpoints específicos y cohesivos
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database.base import get_db
from app.schemas.contact import ContactCreate, ContactResponse
from app.factories.service_factory import ServiceFactory

router = APIRouter()


@router.post(
    "/contact",
    response_model=ContactResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nuevo contacto",
    description="Envía un mensaje de contacto al CEO Andrés Carpintero"
)
async def create_contact(
    contact: ContactCreate,
    db: Session = Depends(get_db)
):
    """
    Crear un nuevo contacto y notificar al CEO

    - **name**: Nombre del contacto (mínimo 2 caracteres)
    - **email**: Email válido del contacto
    - **message**: Mensaje para el CEO (mínimo 10 caracteres)
    """
    try:
        service = ServiceFactory.create_contact_service(db)
        return service.create_contact(contact)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error al crear contacto: {str(e)}"
        )


@router.get(
    "/contacts",
    response_model=List[ContactResponse],
    summary="Listar contactos",
    description="Obtiene lista de todos los contactos registrados"
)
async def get_contacts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Listar todos los contactos con paginación

    - **skip**: Número de registros a saltar (default: 0)
    - **limit**: Número máximo de registros (default: 100)
    """
    service = ServiceFactory.create_contact_service(db)
    return service.get_all_contacts(skip, limit)
