"""
PATRÓN: Observer Pattern + Strategy Pattern
MOTIVO: Notificar eventos sin acoplamiento fuerte, permitiendo múltiples canales de notificación
PRINCIPIO SOLID:
  - Open/Closed: Agregar nuevos notificadores sin modificar código existente
  - Dependency Inversion: Dependencias sobre INotificationService
"""
from abc import ABC, abstractmethod
from typing import List
import logging

logger = logging.getLogger(__name__)


class INotificationService(ABC):
    """Interfaz para servicios de notificación"""

    @abstractmethod
    def notify(self, message: str) -> None:
        """Enviar notificación"""
        pass


class LogNotificationService(INotificationService):
    """
    PATRÓN: Strategy (implementación con logs)
    Estrategia de notificación mediante logging
    """

    def notify(self, message: str) -> None:
        """Registrar notificación en logs"""
        logger.info(f"[NOTIFICACIÓN CEO]: {message}")
        print(f"📧 [NOTIFICACIÓN CEO]: {message}")


class EmailNotificationService(INotificationService):
    """
    PATRÓN: Strategy (implementación con email)
    Estrategia de notificación mediante email
    """

    def __init__(self, ceo_email: str = "andres.carpintero@carpinglass.com"):
        self.ceo_email = ceo_email

    def notify(self, message: str) -> None:
        """Enviar email al CEO (simulado)"""
        logger.info(f"Email enviado a {self.ceo_email}: {message}")
        # En producción: integrar con SMTP, SendGrid, etc.


class CompositeNotificationService(INotificationService):
    """
    PATRÓN: Composite + Observer
    Permite múltiples observadores/notificadores simultáneos
    """

    def __init__(self, services: List[INotificationService]):
        self.services = services

    def notify(self, message: str) -> None:
        """Notificar a todos los servicios registrados"""
        for service in self.services:
            service.notify(message)
