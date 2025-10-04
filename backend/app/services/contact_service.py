"""
PATRÓN: Service Layer + Dependency Injection
MOTIVO: Centralizar lógica de negocio, separándola de controladores y repositorios
PRINCIPIO SOLID:
  - Single Responsibility: Solo maneja lógica de negocio de contactos
  - Dependency Inversion: Depende de IContactRepository (abstracción)
  - Interface Segregation: Interfaces específicas y cohesivas
"""
from typing import List
from app.repositories.contact_repository import IContactRepository
from app.schemas.contact import ContactCreate, ContactResponse
from app.services.notification_service import INotificationService


class ContactService:
    """
    Servicio de lógica de negocio para contactos
    Orquesta repositorios y servicios de notificación
    """

    def __init__(
        self,
        repository: IContactRepository,
        notification_service: INotificationService
    ):
        """
        Inyección de dependencias
        Permite fácil testing con mocks
        """
        self.repository = repository
        self.notification_service = notification_service

    def create_contact(self, contact_data: ContactCreate) -> ContactResponse:
        """
        Crear un nuevo contacto y notificar al CEO
        """
        # Crear contacto en repositorio
        contact = self.repository.create(contact_data)

        # Notificar al CEO (Patrón Observer)
        self.notification_service.notify(
            f"Nuevo contacto de {contact.name} ({contact.email}): {contact.message}"
        )

        return ContactResponse.model_validate(contact)

    def get_all_contacts(self, skip: int = 0, limit: int = 100) -> List[ContactResponse]:
        """Obtener todos los contactos"""
        contacts = self.repository.get_all(skip, limit)
        return [ContactResponse.model_validate(c) for c in contacts]
