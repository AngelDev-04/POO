"""
PATRÓN: Repository Pattern
MOTIVO: Abstraer la lógica de acceso a datos, permitiendo cambiar la implementación sin afectar servicios
PRINCIPIO SOLID:
  - Single Responsibility: Solo maneja persistencia de contactos
  - Open/Closed: Abierto a extensión (nuevas queries) cerrado a modificación
  - Dependency Inversion: Servicios dependen de la abstracción IContactRepository
"""
from abc import ABC, abstractmethod
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.contact import Contact
from app.schemas.contact import ContactCreate


class IContactRepository(ABC):
    """Interfaz del repositorio de contactos"""

    @abstractmethod
    def create(self, contact: ContactCreate) -> Contact:
        """Crear un nuevo contacto"""
        pass

    @abstractmethod
    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        """Obtener contacto por ID"""
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Obtener todos los contactos"""
        pass


class ContactRepository(IContactRepository):
    """
    Implementación concreta del repositorio de contactos
    Maneja todas las operaciones de persistencia
    """

    def __init__(self, db: Session):
        self.db = db

    def create(self, contact: ContactCreate) -> Contact:
        """Crear un nuevo contacto en la base de datos"""
        db_contact = Contact(
            name=contact.name,
            email=contact.email,
            message=contact.message
        )
        self.db.add(db_contact)
        self.db.commit()
        self.db.refresh(db_contact)
        return db_contact

    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        """Obtener un contacto por su ID"""
        return self.db.query(Contact).filter(Contact.id == contact_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Obtener lista de contactos con paginación"""
        return self.db.query(Contact).offset(skip).limit(limit).all()
