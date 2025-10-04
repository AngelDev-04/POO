"""
PATRÓN: Active Record (Model)
MOTIVO: Representar entidades de dominio con comportamiento y persistencia
PRINCIPIO SOLID: Single Responsibility - Cada modelo representa una entidad específica
"""
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.database.base import Base


class Contact(Base):
    """Modelo de contacto con el CEO"""

    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self):
        return f"<Contact(id={self.id}, name={self.name}, email={self.email})>"
