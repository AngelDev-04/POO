"""
Endpoints de redes sociales
PRINCIPIO SOLID: Interface Segregation - Endpoints específicos y cohesivos
"""
from fastapi import APIRouter
from typing import List
from app.schemas.contact import SocialMedia
from app.factories.service_factory import ServiceFactory

router = APIRouter()


@router.get(
    "/socials",
    response_model=List[SocialMedia],
    summary="Obtener redes sociales",
    description="Retorna las redes sociales oficiales de Carpinglass SAS"
)
async def get_social_media():
    """
    Obtener lista de redes sociales de la empresa

    Retorna:
    - LinkedIn
    - Instagram
    - Facebook
    - Twitter
    """
    repository = ServiceFactory.create_social_repository()
    return repository.get_all()
