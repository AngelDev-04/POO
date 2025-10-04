"""
PATRÓN: Data Transfer Object (DTO)
MOTIVO: Separar la representación de datos de la lógica de negocio
PRINCIPIO SOLID: Dependency Inversion - Dependencias sobre abstracciones (esquemas) no sobre implementaciones
"""
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


class ContactBase(BaseModel):
    """Esquema base de contacto"""
    name: str = Field(..., min_length=2, max_length=100, description="Nombre del contacto")
    email: EmailStr = Field(..., description="Email del contacto")
    message: str = Field(..., min_length=10, description="Mensaje del contacto")


class ContactCreate(ContactBase):
    """Esquema para crear un contacto"""
    pass


class ContactResponse(ContactBase):
    """Esquema de respuesta de contacto"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class SocialMedia(BaseModel):
    """Esquema de red social"""
    name: str
    url: str
    icon: str
