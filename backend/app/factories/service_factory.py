"""
PATRÓN: Factory Pattern + Dependency Injection Container
MOTIVO: Centralizar la creación de servicios y gestionar dependencias
PRINCIPIO SOLID:
  - Single Responsibility: Solo crea instancias de servicios
  - Open/Closed: Agregar nuevos servicios sin modificar código existente
  - Dependency Inversion: Clientes dependen de interfaces, no de implementaciones concretas
"""
from sqlalchemy.orm import Session
from app.repositories.contact_repository import ContactRepository, IContactRepository
from app.repositories.social_repository import StaticSocialMediaRepository, ISocialMediaRepository
from app.services.contact_service import ContactService
from app.services.notification_service import (
    INotificationService,
    LogNotificationService,
    CompositeNotificationService
)


class ServiceFactory:
    """
    PATRÓN: Abstract Factory
    Fábrica para crear servicios con sus dependencias configuradas
    """

    @staticmethod
    def create_contact_repository(db: Session) -> IContactRepository:
        """Crear repositorio de contactos"""
        return ContactRepository(db)

    @staticmethod
    def create_social_repository() -> ISocialMediaRepository:
        """Crear repositorio de redes sociales"""
        return StaticSocialMediaRepository()

    @staticmethod
    def create_notification_service() -> INotificationService:
        """
        Crear servicio de notificaciones
        En producción, podría incluir email, SMS, etc.
        """
        return CompositeNotificationService([
            LogNotificationService()
            # Agregar EmailNotificationService() en producción
        ])

    @staticmethod
    def create_contact_service(db: Session) -> ContactService:
        """
        Crear servicio de contactos con todas sus dependencias
        Patrón: Dependency Injection
        """
        repository = ServiceFactory.create_contact_repository(db)
        notification_service = ServiceFactory.create_notification_service()
        return ContactService(repository, notification_service)
