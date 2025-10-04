"""
PATRÓN: Repository Pattern + Strategy Pattern
MOTIVO: Permitir diferentes fuentes de datos para redes sociales (BD, archivo, API externa)
PRINCIPIO SOLID:
  - Open/Closed: Nuevas estrategias sin modificar código existente
  - Liskov Substitution: Cualquier estrategia puede sustituirse
"""
from abc import ABC, abstractmethod
from typing import List
from app.schemas.contact import SocialMedia


class ISocialMediaRepository(ABC):
    """Interfaz para obtener redes sociales"""

    @abstractmethod
    def get_all(self) -> List[SocialMedia]:
        """Obtener todas las redes sociales"""
        pass


class StaticSocialMediaRepository(ISocialMediaRepository):
    """
    PATRÓN: Strategy (implementación estática)
    Estrategia que retorna datos predefinidos de redes sociales
    """

    def get_all(self) -> List[SocialMedia]:
        """Retorna lista estática de redes sociales de Carpinglass"""
        return [
            SocialMedia(
                name="LinkedIn",
                url="https://www.linkedin.com/in/miguel-jaramillo-2374b12a3",
                icon="linkedin"
            ),
            SocialMedia(
                name="Instagram",
                url="https://www.instagram.com/carpinglassas/",
                icon="instagram"
            ),
            SocialMedia(
                name="Facebook",
                url="https://www.facebook.com/1093005450728167",
                icon="facebook"
            ),
            SocialMedia(
                name="WhatsApp",
                url="https://api.whatsapp.com/send?phone=573046814079&text=Hola!%20Quiero%20más%20información%20",
                icon="whatsapp"
            ),
            SocialMedia(
                name="X",
                url="https://x.com/miguel_0245",
                icon="x"
            )
        ]
