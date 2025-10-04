# Patrones de Diseño - Carpinglass SAS

Documentación académica sobre los patrones de diseño implementados en el proyecto.

---

## Tabla de Contenidos

1. [Singleton Pattern](#1-singleton-pattern)
2. [Repository Pattern](#2-repository-pattern)
3. [Factory Pattern](#3-factory-pattern)
4. [Strategy Pattern](#4-strategy-pattern)
5. [Observer Pattern](#5-observer-pattern)
6. [Composite Pattern (Bonus)](#6-composite-pattern-bonus)
7. [Data Transfer Object - DTO (Bonus)](#7-data-transfer-object-dto-bonus)
8. [Resumen de Patrones e Interacciones](#resumen-de-patrones-e-interacciones)

---

## 1. Singleton Pattern

### **Definición**
Garantiza que una clase tenga **una única instancia** y proporciona un punto de acceso global a ella.

### **Ubicación en el proyecto**
- `backend/app/core/config.py`
- `backend/app/database/base.py` (engine de BD)

### **Implementación**

```python
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql://..."
    PROJECT_NAME: str = "Carpinglass SAS"
    VERSION: str = "1.0.0"

    class Config:
        case_sensitive = True

@lru_cache()
def get_settings() -> Settings:
    """Singleton mediante lru_cache"""
    return Settings()

settings = get_settings()
```

### **¿Por qué se utilizó?**

#### **Problema sin Singleton:**
```python
# En main.py
config1 = Settings()  # Lee variables de entorno

# En database/base.py
config2 = Settings()  # Lee variables de entorno OTRA VEZ

# En services/contact_service.py
config3 = Settings()  # Lee variables de entorno OTRA VEZ

# Resultado: 3 objetos diferentes en memoria
# Performance: Lee .env 3 veces (lento)
# Memoria: 3 copias de la misma configuración
```

#### **Solución con Singleton:**
```python
# En main.py
config1 = get_settings()  # Lee .env, crea Settings, cachea

# En database/base.py
config2 = get_settings()  # Retorna instancia cacheada (no lee .env)

# En services/contact_service.py
config3 = get_settings()  # Retorna instancia cacheada (no lee .env)

# Resultado: config1 == config2 == config3 (mismo objeto)
# Performance: Lee .env solo 1 vez (rápido)
# Memoria: 1 sola copia de configuración
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **Consistencia** | Todos los módulos usan la misma configuración | `settings.DATABASE_URL` es igual en toda la app |
| **Performance** | Variables de entorno se leen solo una vez | Primera llamada lee .env, siguientes usan caché |
| **Memoria eficiente** | Una sola instancia en memoria | Ahorra RAM en aplicaciones grandes |
| **Thread-safe** | `lru_cache` usa locks internos | Múltiples requests simultáneos no causan problemas |
| **Fácil testing** | `get_settings.cache_clear()` limpia entre tests | Puedes mockear configuración en tests |

### **Relación con SOLID**

-  **Single Responsibility Principle (SRP)**: La clase `Settings` solo maneja configuración
-  **Dependency Inversion Principle (DIP)**: Módulos dependen de `settings` (abstracción) no de archivos .env

### **Alternativas consideradas**

#### **Alternativa 1: Singleton clásico (descartada)**
```python
class Settings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```
**Por qué NO:** Más código, no thread-safe sin `threading.Lock`, menos Pythonic.

#### **Alternativa 2: Variables globales (descartada)**
```python
DATABASE_URL = os.getenv("DATABASE_URL")
PROJECT_NAME = "Carpinglass SAS"
```
**Por qué NO:** Sin validación de tipos, sin estructura, difícil de testear.

### **Diagrama de flujo**

```
Primera llamada:
  get_settings() → Settings() → Lee .env → Valida datos → Cachea resultado → Retorna

Segunda llamada:
  get_settings() → Revisa caché → Retorna instancia cacheada (sin crear nueva)

Tercera llamada:
  get_settings() → Revisa caché → Retorna instancia cacheada (sin crear nueva)
```

---

## 2. Repository Pattern

### **Definición**
Abstrae la lógica de acceso a datos, actuando como una capa intermedia entre la lógica de negocio y la fuente de datos.

### **Ubicación en el proyecto**
- `backend/app/repositories/contact_repository.py`
- `backend/app/repositories/social_repository.py`

### **Implementación**

```python
from abc import ABC, abstractmethod
from typing import List, Optional

# INTERFAZ (contrato)
class IContactRepository(ABC):
    @abstractmethod
    def create(self, contact: ContactCreate) -> Contact:
        pass

    @abstractmethod
    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        pass

    @abstractmethod
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        pass

# IMPLEMENTACIÓN CONCRETA (PostgreSQL)
class ContactRepository(IContactRepository):
    def __init__(self, db: Session):
        self.db = db

    def create(self, contact: ContactCreate) -> Contact:
        db_contact = Contact(**contact.dict())
        self.db.add(db_contact)
        self.db.commit()
        self.db.refresh(db_contact)
        return db_contact

    def get_by_id(self, contact_id: int) -> Optional[Contact]:
        return self.db.query(Contact).filter(Contact.id == contact_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        return self.db.query(Contact).offset(skip).limit(limit).all()
```

### **¿Por qué se utilizó?**

#### **Problema sin Repository:**
```python
# En contact_service.py (lógica de negocio mezclada con BD)
class ContactService:
    def create_contact(self, db: Session, contact: ContactCreate):
        # LÓGICA DE BD DIRECTAMENTE EN EL SERVICIO (MALO)
        db_contact = Contact(
            name=contact.name,
            email=contact.email,
            message=contact.message
        )
        db.add(db_contact)
        db.commit()
        db.refresh(db_contact)

        # Lógica de negocio
        self.notification_service.notify(f"Nuevo contacto: {contact.name}")
        return db_contact

# Problemas:
# 1. Servicio sabe detalles de SQLAlchemy (acoplamiento)
# 2. No puedes cambiar de PostgreSQL a MongoDB sin reescribir el servicio
# 3. Testing difícil (necesitas BD real)
# 4. Violación de Single Responsibility (mezcla lógica de negocio con persistencia)
```

#### **Solución con Repository:**
```python
# En contact_service.py (limpio, solo lógica de negocio)
class ContactService:
    def __init__(self, repository: IContactRepository, notification: INotificationService):
        self.repository = repository
        self.notification = notification

    def create_contact(self, contact: ContactCreate):
        # Delegamos persistencia al repositorio
        created_contact = self.repository.create(contact)

        # Solo lógica de negocio aquí
        self.notification.notify(f"Nuevo contacto: {created_contact.name}")
        return created_contact

# Ventajas:
# 1. Servicio NO sabe si es PostgreSQL, MongoDB o archivo
# 2. Fácil cambiar implementación (solo cambias en Factory)
# 3. Testing fácil (mock del repository)
# 4. Respeta Single Responsibility (cada clase una cosa)
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **Separación de responsabilidades** | Servicio NO conoce detalles de BD | `ContactService` no usa SQLAlchemy directamente |
| **Testeable** | Puedes mockear repositorio sin BD real | `MockContactRepository` para tests |
| **Cambio de tecnología fácil** | Cambiar de SQL a NoSQL sin tocar servicios | Crear `MongoContactRepository` implementando `IContactRepository` |
| **Reutilizable** | Mismo repositorio en múltiples servicios | `ContactRepository` usado por varios endpoints |
| **Query centralizada** | Todas las queries de contactos en un lugar | Fácil optimizar/auditar queries |

### **Relación con SOLID**

-  **Single Responsibility (SRP)**: Repositorio solo maneja persistencia
-  **Open/Closed (OCP)**: Agregar `get_by_email()` sin modificar código existente
-  **Liskov Substitution (LSP)**: Cualquier `IContactRepository` puede sustituirse
-  **Dependency Inversion (DIP)**: Servicios dependen de `IContactRepository` (interfaz), no de `ContactRepository` (implementación)

### **Ejemplo de extensibilidad**

```python
# HOY: PostgreSQL
class ContactRepository(IContactRepository):
    def create(self, contact):
        # SQLAlchemy queries
        pass

# MAÑANA: Agregar caché sin modificar ContactService
class CachedContactRepository(IContactRepository):
    def __init__(self, db: Session, cache: Redis):
        self.db = db
        self.cache = cache

    def create(self, contact):
        result = # ... guardar en PostgreSQL
        self.cache.set(f"contact:{result.id}", result)  # Cachear
        return result

    def get_by_id(self, contact_id):
        # Intentar leer de caché primero
        cached = self.cache.get(f"contact:{contact_id}")
        if cached:
            return cached
        # Si no está en caché, leer de BD
        return self.db.query(Contact).filter_by(id=contact_id).first()

# En ServiceFactory cambias:
def create_contact_repository(db):
    return CachedContactRepository(db, redis_client)

# ContactService NO necesita cambiar NADA
```

### **Diagrama de flujo**

```
Endpoint
    ↓
ContactService
    ↓ (usa IContactRepository - interfaz)
    ↓
ContactRepository (implementación concreta)
    ↓
PostgreSQL

Si cambias a MongoDB:

Endpoint
    ↓
ContactService (SIN CAMBIOS)
    ↓ (usa IContactRepository - interfaz)
    ↓
MongoContactRepository (nueva implementación)
    ↓
MongoDB
```

---

## 3. Factory Pattern

### **Definición**
Centraliza la creación de objetos complejos con sus dependencias, ocultando la lógica de instanciación.

### **Ubicación en el proyecto**
- `backend/app/factories/service_factory.py`

### **Implementación**

```python
class ServiceFactory:
    """
    PATRÓN: Abstract Factory
    Crea familias de objetos relacionados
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
        """Crear servicio de notificaciones"""
        return CompositeNotificationService([
            LogNotificationService()
            # Agregar EmailNotificationService() en producción
        ])

    @staticmethod
    def create_contact_service(db: Session) -> ContactService:
        """
        Crear servicio completo con todas sus dependencias
        DEPENDENCY INJECTION automático
        """
        repository = ServiceFactory.create_contact_repository(db)
        notification_service = ServiceFactory.create_notification_service()
        return ContactService(repository, notification_service)
```

### **¿Por qué se utilizó?**

#### **Problema sin Factory:**
```python
# En CADA endpoint tienes que repetir esto:
@router.post("/contact")
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    # Crear repositorio
    repository = ContactRepository(db)

    # Crear notificador
    log_notifier = LogNotificationService()
    composite_notifier = CompositeNotificationService([log_notifier])

    # Crear servicio
    service = ContactService(repository, composite_notifier)

    # Finalmente usar servicio
    return service.create_contact(contact)

# EN OTRO ENDPOINT:
@router.get("/contacts")
def get_contacts(db: Session = Depends(get_db)):
    # REPETIR TODO OTRA VEZ (DRY violation)
    repository = ContactRepository(db)
    log_notifier = LogNotificationService()
    composite_notifier = CompositeNotificationService([log_notifier])
    service = ContactService(repository, composite_notifier)
    return service.get_all_contacts()

# Problemas:
# 1. Código duplicado en cada endpoint
# 2. Si cambias LogNotification a EmailNotification, cambias 10+ archivos
# 3. Difícil de mantener
# 4. Olvidar una dependencia causa bugs
```

#### **Solución con Factory:**
```python
# En TODOS los endpoints:
@router.post("/contact")
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    service = ServiceFactory.create_contact_service(db)  # 1 LÍNEA
    return service.create_contact(contact)

@router.get("/contacts")
def get_contacts(db: Session = Depends(get_db)):
    service = ServiceFactory.create_contact_service(db)  # 1 LÍNEA
    return service.get_all_contacts()

# Ventajas:
# 1. Una sola línea por endpoint (DRY)
# 2. Cambiar LogNotification a EmailNotification: 1 cambio en Factory
# 3. Fácil de mantener
# 4. Imposible olvidar dependencias
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **DRY (Don't Repeat Yourself)** | Lógica de creación en UN solo lugar | Crear servicio: 1 línea en endpoints |
| **Centralización** | Cambios de configuración en un solo archivo | Cambiar notificador: solo editas Factory |
| **Encapsulación** | Oculta complejidad de creación | Endpoints no saben qué dependencias necesita `ContactService` |
| **Dependency Injection** | Inyecta dependencias automáticamente | Factory conecta repositorio + notificador + servicio |
| **Testing** | Fácil crear mocks | `MockServiceFactory` para tests |
| **Configuración por entorno** | Diferentes implementaciones según entorno | Dev: LogNotification, Prod: EmailNotification |

### **Relación con SOLID**

-  **Single Responsibility (SRP)**: Factory solo crea objetos
-  **Open/Closed (OCP)**: Agregar nuevos servicios sin modificar endpoints
-  **Dependency Inversion (DIP)**: Retorna interfaces (`IContactRepository`), no implementaciones

### **Configuración por entorno (ejemplo real)**

```python
@staticmethod
def create_notification_service() -> INotificationService:
    """Diferentes notificadores según entorno"""

    if settings.ENVIRONMENT == "production":
        # Producción: Email + SMS + Slack
        return CompositeNotificationService([
            LogNotificationService(),
            EmailNotificationService(
                smtp_server=settings.SMTP_SERVER,
                from_email=settings.FROM_EMAIL
            ),
            SMSNotificationService(
                twilio_sid=settings.TWILIO_SID,
                twilio_token=settings.TWILIO_TOKEN
            ),
            SlackNotificationService(
                webhook_url=settings.SLACK_WEBHOOK
            )
        ])

    elif settings.ENVIRONMENT == "staging":
        # Staging: Solo Email y Logs
        return CompositeNotificationService([
            LogNotificationService(),
            EmailNotificationService()
        ])

    else:  # development
        # Desarrollo: Solo Logs (no molestar al CEO en dev)
        return LogNotificationService()

# Cambiar entorno: solo variable de entorno
# Endpoints NO cambian NADA
```

### **Diagrama de dependencias**

```
Endpoint
    ↓
ServiceFactory.create_contact_service(db)
    ↓
    ├─→ create_contact_repository(db)
    │       └─→ ContactRepository(db)
    │
    ├─→ create_notification_service()
    │       └─→ CompositeNotificationService([
    │               LogNotificationService()
    │           ])
    │
    └─→ ContactService(repository, notification_service)
```

---

## 4. Strategy Pattern

### **Definición**
Define una familia de algoritmos, encapsula cada uno y los hace intercambiables. Permite que el algoritmo varíe independientemente de los clientes que lo usan.

### **Ubicación en el proyecto**
- `backend/app/repositories/social_repository.py` (fuentes de datos)
- `backend/app/services/notification_service.py` (canales de notificación)

### **Implementación - Ejemplo 1: Fuentes de datos**

```python
# ESTRATEGIA BASE (interfaz)
class ISocialMediaRepository(ABC):
    @abstractmethod
    def get_all(self) -> List[SocialMedia]:
        pass

# ESTRATEGIA 1: Datos estáticos (actual)
class StaticSocialMediaRepository(ISocialMediaRepository):
    def get_all(self) -> List[SocialMedia]:
        return [
            SocialMedia(name="LinkedIn", url="...", icon="linkedin"),
            SocialMedia(name="Instagram", url="...", icon="instagram"),
        ]

# ESTRATEGIA 2: Base de datos (futuro)
class DatabaseSocialMediaRepository(ISocialMediaRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_all(self) -> List[SocialMedia]:
        return self.db.query(SocialMedia).all()

# ESTRATEGIA 3: API externa (futuro)
class ExternalAPISocialMediaRepository(ISocialMediaRepository):
    def __init__(self, api_url: str, api_key: str):
        self.api_url = api_url
        self.api_key = api_key

    def get_all(self) -> List[SocialMedia]:
        response = requests.get(
            f"{self.api_url}/socials",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        return response.json()
```

### **Implementación - Ejemplo 2: Canales de notificación**

```python
# ESTRATEGIA BASE
class INotificationService(ABC):
    @abstractmethod
    def notify(self, message: str) -> None:
        pass

# ESTRATEGIA 1: Logs
class LogNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        logger.info(f"[NOTIFICACIÓN]: {message}")

# ESTRATEGIA 2: Email
class EmailNotificationService(INotificationService):
    def __init__(self, smtp_server: str, from_email: str):
        self.smtp_server = smtp_server
        self.from_email = from_email

    def notify(self, message: str) -> None:
        # Enviar email al CEO
        send_email(
            to=settings.CEO_EMAIL,
            subject="Nuevo contacto",
            body=message
        )

# ESTRATEGIA 3: SMS
class SMSNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        # Enviar SMS vía Twilio
        pass

# ESTRATEGIA 4: Slack
class SlackNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        # Enviar a canal de Slack
        pass
```

### **¿Por qué se utilizó?**

#### **Problema sin Strategy:**
```python
# Código rígido, difícil de extender
class NotificationService:
    def notify(self, message: str, channel: str):
        if channel == "log":
            logger.info(message)
        elif channel == "email":
            send_email(message)
        elif channel == "sms":
            send_sms(message)
        elif channel == "slack":
            send_slack(message)
        #  Para agregar nuevo canal, modificas ESTA clase (viola OCP)

# Problemas:
# 1. Clase crece infinitamente (viola SRP)
# 2. No puedes combinar canales fácilmente
# 3. Testing difícil (no puedes mockear canales individualmente)
# 4. Viola Open/Closed (modificas clase existente para agregar)
```

#### **Solución con Strategy:**
```python
# Cada estrategia es independiente
log_notifier = LogNotificationService()
email_notifier = EmailNotificationService()
sms_notifier = SMSNotificationService()

# Puedes intercambiarlas fácilmente
notification: INotificationService = log_notifier  # Dev
notification: INotificationService = email_notifier  # Prod

# Agregar nueva estrategia: crear nueva clase (NO modificar existentes)
class WhatsAppNotificationService(INotificationService):
    def notify(self, message: str):
        # Enviar por WhatsApp
        pass

#  Respeta Open/Closed (abierto a extensión, cerrado a modificación)
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **Intercambiabilidad** | Cambiar algoritmo sin modificar cliente | Cambiar de Log a Email sin tocar `ContactService` |
| **Extensibilidad** | Agregar nuevas estrategias sin modificar código | Nueva estrategia `WhatsAppNotificationService` |
| **Testing aislado** | Testear cada estrategia independientemente | Test solo de `LogNotificationService` |
| **Configuración runtime** | Elegir estrategia en tiempo de ejecución | Según `settings.ENVIRONMENT` usar Log o Email |
| **Combinable** | Usar múltiples estrategias (con Composite) | Log + Email + SMS simultáneamente |

### **Relación con SOLID**

-  **Single Responsibility (SRP)**: Cada estrategia una responsabilidad
-  **Open/Closed (OCP)**: Agregar estrategias sin modificar existentes
-  **Liskov Substitution (LSP)**: Cualquier `INotificationService` puede sustituirse
-  **Dependency Inversion (DIP)**: Cliente depende de interfaz, no de implementación

### **Cambio de estrategia en tiempo real**

```python
# En ServiceFactory
@staticmethod
def create_social_repository() -> ISocialMediaRepository:
    # Estrategia según configuración
    if settings.SOCIAL_DATA_SOURCE == "database":
        db = next(get_db())
        return DatabaseSocialMediaRepository(db)
    elif settings.SOCIAL_DATA_SOURCE == "api":
        return ExternalAPISocialMediaRepository(
            api_url=settings.SOCIAL_API_URL,
            api_key=settings.SOCIAL_API_KEY
        )
    else:  # default: static
        return StaticSocialMediaRepository()

# Cambiar estrategia: solo variable de entorno
# SOCIAL_DATA_SOURCE=database  → Lee de PostgreSQL
# SOCIAL_DATA_SOURCE=api       → Lee de API externa
# SOCIAL_DATA_SOURCE=static    → Datos hardcoded
```

### **Diagrama de flujo**

```
Cliente (ContactService)
    ↓
Usa: INotificationService (interfaz)
    ↓
Estrategias disponibles:
    ├─→ LogNotificationService
    ├─→ EmailNotificationService
    ├─→ SMSNotificationService
    └─→ SlackNotificationService

Factory decide cuál usar según entorno/config
```

---

## 5. Observer Pattern

### **Definición**
Define una dependencia uno-a-muchos entre objetos, de modo que cuando un objeto cambia de estado, todos sus dependientes son notificados automáticamente.

### **Ubicación en el proyecto**
- `backend/app/services/notification_service.py` (CompositeNotificationService)
- `backend/app/services/contact_service.py` (notifica cuando se crea contacto)

### **Implementación**

```python
# SUJETO OBSERVADO
class ContactService:
    def __init__(self, repository: IContactRepository, notification_service: INotificationService):
        self.repository = repository
        self.notification_service = notification_service  # Lista de observadores

    def create_contact(self, contact_data: ContactCreate) -> ContactResponse:
        # 1. Crear contacto (evento)
        contact = self.repository.create(contact_data)

        # 2. NOTIFICAR a todos los observadores
        self.notification_service.notify(
            f"Nuevo contacto de {contact.name} ({contact.email}): {contact.message}"
        )

        return ContactResponse.model_validate(contact)

# OBSERVADORES (múltiples)
class CompositeNotificationService(INotificationService):
    """
    PATRÓN: Composite + Observer
    Permite múltiples observadores simultáneos
    """
    def __init__(self, services: List[INotificationService]):
        self.services = services  # Lista de observadores

    def notify(self, message: str) -> None:
        """Notificar a TODOS los observadores"""
        for service in self.services:
            service.notify(message)

# OBSERVADOR 1
class LogNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        logger.info(f"📧 [NOTIFICACIÓN CEO]: {message}")

# OBSERVADOR 2
class EmailNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        send_email(
            to=settings.CEO_EMAIL,
            subject="Nuevo contacto",
            body=message
        )

# OBSERVADOR 3
class SlackNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        send_slack_message(channel="#contactos", text=message)
```

### **¿Por qué se utilizó?**

#### **Problema sin Observer:**
```python
# Acoplamiento fuerte - el servicio conoce TODOS los notificadores
class ContactService:
    def create_contact(self, contact):
        # Crear contacto
        created = self.repository.create(contact)

        # Notificaciones hardcoded (MALO)
        logger.info(f"Contacto: {created.name}")
        send_email(to=CEO_EMAIL, message=f"Contacto: {created.name}")
        send_sms(to=CEO_PHONE, message=f"Contacto: {created.name}")
        send_slack(channel="#contactos", message=f"Contacto: {created.name}")

        # Problemas:
        # 1. ContactService sabe de email, SMS, Slack (acoplamiento)
        # 2. Agregar WhatsApp: modificar ContactService (viola OCP)
        # 3. No puedes desactivar Slack sin modificar código
        # 4. Testing difícil (envía emails reales en tests)

        return created
```

#### **Solución con Observer:**
```python
# Desacoplamiento - el servicio NO conoce a los observadores
class ContactService:
    def __init__(self, repository, notification_service: INotificationService):
        self.notification_service = notification_service  # Abstracción

    def create_contact(self, contact):
        # Crear contacto
        created = self.repository.create(contact)

        # Notificar (NO sabe quién escucha)
        self.notification_service.notify(f"Contacto: {created.name}")

        # Ventajas:
        # 1. ContactService NO sabe si es email, SMS o Slack
        # 2. Agregar WhatsApp: agregar observador en Factory (NO tocar ContactService)
        # 3. Desactivar Slack: quitar de lista en Factory
        # 4. Testing fácil (MockNotificationService)

        return created

# Configuración de observadores en Factory
@staticmethod
def create_notification_service() -> INotificationService:
    return CompositeNotificationService([
        LogNotificationService(),
        EmailNotificationService(),
        SlackNotificationService()
    ])
    # Agregar/quitar observadores aquí (UN solo lugar)
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **Desacoplamiento** | Sujeto NO conoce a los observadores | `ContactService` no sabe si notifica por email o Slack |
| **Múltiples observadores** | Un evento → muchos listeners | Crear contacto → Log + Email + Slack |
| **Agregar/quitar dinámicamente** | Modificar lista de observadores sin tocar código | Agregar `WhatsAppNotificationService` en Factory |
| **Respuesta a eventos** | Reaccionar automáticamente a cambios | Contacto creado → CEO notificado |
| **Testing independiente** | Testear observadores por separado | Mock solo email, sin ejecutar Slack |

### **Relación con SOLID**

-  **Single Responsibility (SRP)**: Cada observador una responsabilidad
-  **Open/Closed (OCP)**: Agregar observadores sin modificar `ContactService`
-  **Dependency Inversion (DIP)**: Depende de `INotificationService`, no de implementaciones

### **Flujo de notificación completo**

```
1. Cliente envía POST /api/v1/contact

2. Endpoint llama ContactService.create_contact()

3. ContactService:
   - Guarda contacto en BD
   - Llama notification_service.notify("Nuevo contacto...")

4. CompositeNotificationService (observador compuesto):
   - Itera sobre lista de observadores
   - Llama notify() en cada uno:

     4.1. LogNotificationService.notify()
          → Imprime en consola: "📧 [NOTIFICACIÓN CEO]: Nuevo contacto..."

     4.2. EmailNotificationService.notify()
          → Envía email a andres.carpintero@carpinglass.com

     4.3. SlackNotificationService.notify()
          → Envía mensaje a canal #contactos de Slack

5. Respuesta exitosa al cliente
```

### **Agregar nuevo observador (ejemplo práctico)**

```python
# 1. Crear nuevo observador
class WhatsAppNotificationService(INotificationService):
    def __init__(self, phone_number: str):
        self.phone_number = phone_number

    def notify(self, message: str) -> None:
        # Usar API de WhatsApp Business
        whatsapp_client.send_message(
            to=self.phone_number,
            message=message
        )

# 2. Agregar a Factory (UN solo cambio)
@staticmethod
def create_notification_service() -> INotificationService:
    return CompositeNotificationService([
        LogNotificationService(),
        EmailNotificationService(),
        SlackNotificationService(),
        WhatsAppNotificationService(phone="+573046814079")  # ← NUEVO
    ])

# 3. ContactService NO cambia NADA
# Ahora automáticamente notifica por WhatsApp también
```

### **Diagrama de interacción**

```
ContactService (Sujeto)
    ↓ notify("Nuevo contacto...")
    ↓
CompositeNotificationService (Observador compuesto)
    ├─→ LogNotificationService (Observador 1)
    │       → logger.info(...)
    │
    ├─→ EmailNotificationService (Observador 2)
    │       → send_email(...)
    │
    └─→ SlackNotificationService (Observador 3)
            → send_slack(...)
```

---

## 6. Composite Pattern (Bonus)

### **Definición**
Compone objetos en estructuras de árbol para representar jerarquías parte-todo. Permite tratar objetos individuales y composiciones de manera uniforme.

### **Ubicación en el proyecto**
- `backend/app/services/notification_service.py` (CompositeNotificationService)

### **Implementación**

```python
# COMPONENTE BASE (interfaz común)
class INotificationService(ABC):
    @abstractmethod
    def notify(self, message: str) -> None:
        pass

# HOJA (componente individual)
class LogNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        logger.info(message)

class EmailNotificationService(INotificationService):
    def notify(self, message: str) -> None:
        send_email(message)

# COMPUESTO (contiene múltiples componentes)
class CompositeNotificationService(INotificationService):
    def __init__(self, services: List[INotificationService]):
        self.services = services  # Lista de componentes

    def notify(self, message: str) -> None:
        """Delega a TODOS los componentes"""
        for service in self.services:
            service.notify(message)

    # Métodos para gestionar hijos
    def add(self, service: INotificationService):
        self.services.append(service)

    def remove(self, service: INotificationService):
        self.services.remove(service)
```

### **¿Por qué se utilizó?**

#### **Problema sin Composite:**
```python
# Tratar múltiples notificadores manualmente
class ContactService:
    def __init__(self, log_notifier, email_notifier, slack_notifier):
        self.log_notifier = log_notifier
        self.email_notifier = email_notifier
        self.slack_notifier = slack_notifier

    def create_contact(self, contact):
        created = self.repository.create(contact)

        # Llamar cada uno manualmente (TEDIOSO)
        self.log_notifier.notify(f"Contacto: {created.name}")
        self.email_notifier.notify(f"Contacto: {created.name}")
        self.slack_notifier.notify(f"Contacto: {created.name}")

        # Problemas:
        # 1. Repetir código para cada notificador
        # 2. Agregar nuevo: modificar __init__ y create_contact
        # 3. No es escalable (10 notificadores = 10 líneas)
```

#### **Solución con Composite:**
```python
# Tratar individual y grupo uniformemente
class ContactService:
    def __init__(self, notification_service: INotificationService):
        self.notification_service = notification_service  # Puede ser 1 o muchos

    def create_contact(self, contact):
        created = self.repository.create(contact)

        # UNA sola llamada (trata individual y grupo igual)
        self.notification_service.notify(f"Contacto: {created.name}")

        # Ventajas:
        # 1. No sabe si es 1 o 100 notificadores
        # 2. Agregar nuevo: solo modificar lista en Factory
        # 3. Escalable (transparente)
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **Uniformidad** | Trata individual y grupo igual | `notify()` funciona con 1 o múltiples notificadores |
| **Transparencia** | Cliente no sabe si es hoja o compuesto | `ContactService` no sabe cuántos notificadores hay |
| **Escalabilidad** | Agregar componentes sin modificar cliente | De 3 a 10 notificadores sin cambiar `ContactService` |
| **Jerarquías complejas** | Compuestos dentro de compuestos | Email + (SMS + WhatsApp) |
| **Simplificación** | Una interfaz para todo | `INotificationService.notify()` para todos |

### **Relación con SOLID**

-  **Open/Closed (OCP)**: Agregar componentes sin modificar código
-  **Interface Segregation (ISP)**: Interfaz común simple (`notify()`)
-  **Liskov Substitution (LSP)**: Hoja y Compuesto intercambiables

### **Jerarquías complejas (ejemplo avanzado)**

```python
# Notificadores individuales (hojas)
log = LogNotificationService()
email = EmailNotificationService()
sms = SMSNotificationService()
slack = SlackNotificationService()
whatsapp = WhatsAppNotificationService()

# Compuesto 1: Mensajería instantánea
instant_messaging = CompositeNotificationService([
    slack,
    whatsapp
])

# Compuesto 2: Crítico (email + SMS)
critical = CompositeNotificationService([
    email,
    sms
])

# Compuesto raíz: Todos
all_notifications = CompositeNotificationService([
    log,
    instant_messaging,  # ← Compuesto dentro de compuesto
    critical            # ← Compuesto dentro de compuesto
])

# Usar
service = ContactService(repository, all_notifications)
service.create_contact(contact)
# Notifica: Log + Slack + WhatsApp + Email + SMS
```

### **Diagrama de jerarquía**

```
CompositeNotificationService (raíz)
    ├─→ LogNotificationService (hoja)
    │
    ├─→ CompositeNotificationService (compuesto)
    │       ├─→ SlackNotificationService (hoja)
    │       └─→ WhatsAppNotificationService (hoja)
    │
    └─→ CompositeNotificationService (compuesto)
            ├─→ EmailNotificationService (hoja)
            └─→ SMSNotificationService (hoja)

Llamar notify() en raíz → se propaga a TODOS los nodos
```

---

## 7. Data Transfer Object - DTO (Bonus)

### **Definición**
Objeto que transporta datos entre procesos, sin lógica de negocio. Separa la representación de datos de la lógica.

### **Ubicación en el proyecto**
- `backend/app/schemas/contact.py`

### **Implementación**

```python
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

# DTO BASE
class ContactBase(BaseModel):
    """Campos comunes de contacto"""
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    message: str = Field(..., min_length=10)

# DTO PARA CREAR (input)
class ContactCreate(ContactBase):
    """DTO para recibir datos del cliente"""
    pass

# DTO PARA RESPUESTA (output)
class ContactResponse(ContactBase):
    """DTO para retornar al cliente"""
    id: int
    created_at: datetime

    class Config:
        from_attributes = True  # Permite crear desde modelo ORM

# DTO PARA REDES SOCIALES
class SocialMedia(BaseModel):
    """DTO de red social"""
    name: str
    url: str
    icon: str
```

### **¿Por qué se utilizó?**

#### **Problema sin DTO:**
```python
# Usar modelo de BD directamente (MALO)
from app.models.contact import Contact

@router.post("/contact")
def create_contact(contact: Contact, db: Session):  # ← Modelo de BD como input
    db.add(contact)
    db.commit()
    return contact  # ← Expone campos internos de BD

# Problemas:
# 1. Cliente puede enviar "id" y sobreescribir IDs
# 2. Cliente puede enviar "created_at" y manipular timestamps
# 3. Expones estructura interna de BD (acoplamiento)
# 4. Cambiar BD requiere cambiar API (rompe contratos)
# 5. No hay validación de datos de entrada
```

#### **Solución con DTO:**
```python
# Usar DTO (BUENO)
@router.post("/contact", response_model=ContactResponse)
def create_contact(contact: ContactCreate, db: Session):  # ← DTO de input
    # ContactCreate solo tiene: name, email, message
    # Cliente NO puede enviar id o created_at

    db_contact = Contact(**contact.dict())
    db.add(db_contact)
    db.commit()
    db.refresh(db_contact)

    return ContactResponse.model_validate(db_contact)  # ← DTO de output

# Ventajas:
# 1. Cliente NO puede manipular id o created_at
# 2. Validación automática (email válido, name >= 2 chars)
# 3. Estructura de BD oculta (desacoplamiento)
# 4. Cambiar BD no afecta API (mantienes contrato)
# 5. Documentación automática en Swagger
```

### **Ventajas**

| Ventaja | Explicación | Ejemplo en el proyecto |
|---------|-------------|------------------------|
| **Separación de capas** | API ≠ Base de datos | `ContactCreate` (API) vs `Contact` (BD) |
| **Validación** | Pydantic valida tipos y constraints | `email: EmailStr` valida formato |
| **Seguridad** | Cliente no envía campos sensibles | No puede enviar `id` o `created_at` |
| **Documentación** | Swagger genera docs automáticas | `/docs` muestra esquemas claros |
| **Versionado** | Mantener múltiples versiones de API | `ContactV1` vs `ContactV2` |
| **Transformación** | Formatear datos antes de responder | Ocultar campos internos |

### **Relación con SOLID**

-  **Single Responsibility (SRP)**: DTO solo transporta datos, modelo solo persiste
-  **Dependency Inversion (DIP)**: Capas dependen de DTOs (abstracciones), no de modelos de BD

### **Ejemplo de validación automática**

```python
# Schema con validaciones
class ContactCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr  # Valida formato email
    message: str = Field(..., min_length=10)

# Cliente envía datos inválidos
POST /api/v1/contact
{
  "name": "A",  # ❌ Muy corto (< 2 chars)
  "email": "no-es-email",  # ❌ Formato inválido
  "message": "Hola"  # ❌ Muy corto (< 10 chars)
}

# Pydantic responde automáticamente:
HTTP 422 Unprocessable Entity
{
  "detail": [
    {
      "loc": ["body", "name"],
      "msg": "ensure this value has at least 2 characters",
      "type": "value_error.any_str.min_length"
    },
    {
      "loc": ["body", "email"],
      "msg": "value is not a valid email address",
      "type": "value_error.email"
    },
    {
      "loc": ["body", "message"],
      "msg": "ensure this value has at least 10 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

### **Separación de Input y Output**

```python
# INPUT DTO (lo que recibe la API)
class ContactCreate(BaseModel):
    name: str
    email: EmailStr
    message: str
    # NO incluye: id, created_at (generados por BD)

# OUTPUT DTO (lo que retorna la API)
class ContactResponse(BaseModel):
    id: int  # ← Incluido en respuesta
    name: str
    email: EmailStr
    message: str
    created_at: datetime  # ← Incluido en respuesta

    class Config:
        from_attributes = True

# Flujo:
# 1. Cliente envía ContactCreate (sin id, sin created_at)
# 2. Backend guarda en BD (BD genera id y created_at)
# 3. Backend retorna ContactResponse (con id y created_at)
```

### **Diagrama de flujo**

```
Cliente
    ↓ (envía JSON)
ContactCreate (DTO input)
    ↓ (validación automática)
Endpoint
    ↓ (convierte a modelo BD)
Contact (modelo ORM)
    ↓ (guarda en PostgreSQL)
Base de Datos
    ↓ (lee de BD)
Contact (modelo ORM)
    ↓ (convierte a DTO output)
ContactResponse (DTO output)
    ↓ (serializa a JSON)
Cliente
```

---

## Resumen de Patrones e Interacciones

### **Mapa de patrones por capa**

```
┌─────────────────────────────────────────────────────────┐
│ CAPA: API / Endpoints                                    │
│ Patrón: DTO (Data Transfer Objects)                     │
│ - ContactCreate, ContactResponse, SocialMedia           │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│ CAPA: Servicios (Lógica de negocio)                     │
│ Patrón: Observer (notificación de eventos)              │
│ - ContactService notifica cuando se crea contacto       │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│ CAPA: Repositorios (Acceso a datos)                     │
│ Patrón: Repository (abstracción de BD)                  │
│ Patrón: Strategy (diferentes fuentes de datos)          │
│ - ContactRepository, SocialMediaRepository              │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│ CAPA: Persistencia                                       │
│ - PostgreSQL (contactos)                                 │
│ - Datos estáticos (redes sociales)                       │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│ CAPA: Infraestructura                                    │
│ Patrón: Singleton (configuración única)                 │
│ Patrón: Factory (creación de dependencias)              │
│ Patrón: Composite (múltiples notificadores)             │
│ - Settings, ServiceFactory, CompositeNotification       │
└─────────────────────────────────────────────────────────┘
```

### **Interacción entre patrones (flujo completo)**

```
1. Request: POST /api/v1/contact
   ↓
2. Endpoint recibe ContactCreate (DTO)
   ↓
3. ServiceFactory crea ContactService (Factory)
   ├─→ Crea ContactRepository (Factory + Repository)
   └─→ Crea CompositeNotificationService (Factory + Composite)
   ↓
4. ContactService.create_contact()
   ├─→ ContactRepository.create() (Repository + Strategy)
   │   └─→ Guarda en PostgreSQL
   │
   └─→ CompositeNotificationService.notify() (Observer + Composite)
       ├─→ LogNotificationService.notify() (Strategy)
       └─→ EmailNotificationService.notify() (Strategy)
   ↓
5. Retorna ContactResponse (DTO)
```

### **Tabla comparativa de patrones**

| Patrón | Problema que resuelve | Beneficio principal | SOLID aplicado |
|--------|----------------------|---------------------|----------------|
| **Singleton** | Múltiples instancias de config | Una sola fuente de verdad | SRP, DIP |
| **Repository** | Lógica de BD en servicios | Separación de responsabilidades | SRP, OCP, DIP |
| **Factory** | Creación manual de dependencias | Centralización y DI automática | SRP, OCP, DIP |
| **Strategy** | Algoritmos hardcoded | Intercambiabilidad | OCP, LSP |
| **Observer** | Acoplamiento fuerte en notificaciones | Desacoplamiento | OCP, DIP |
| **Composite** | Tratar grupo e individual diferente | Uniformidad | OCP, ISP, LSP |
| **DTO** | Exponer estructura de BD | Separación API/BD | SRP, DIP |

### **Principios SOLID aplicados**

| Principio | Patrones que lo aplican |
|-----------|------------------------|
| **S** - Single Responsibility | Singleton, Repository, Factory, DTO |
| **O** - Open/Closed | Repository, Factory, Strategy, Observer, Composite |
| **L** - Liskov Substitution | Repository, Strategy, Composite |
| **I** - Interface Segregation | Repository, Factory, Composite |
| **D** - Dependency Inversion | Singleton, Repository, Factory, Strategy, Observer, DTO |

### **¿Por qué estos patrones juntos?**

1. **Singleton** → Configuración única compartida
2. **Repository** → Separa lógica de BD
3. **Factory** → Conecta repositorios + servicios + notificadores
4. **Strategy** → Permite cambiar implementaciones (BD, notificadores)
5. **Observer** → Desacopla eventos de reacciones
6. **Composite** → Maneja múltiples notificadores como uno
7. **DTO** → Separa API de BD

**Resultado:** Arquitectura limpia, mantenible, testeable y escalable.

---

## Referencias

- **Design Patterns: Elements of Reusable Object-Oriented Software** - Gang of Four (GoF)
- **Clean Architecture** - Robert C. Martin
- **SOLID Principles** - Robert C. Martin
- **FastAPI Documentation** - https://fastapi.tiangolo.com/
- **Pydantic Documentation** - https://docs.pydantic.dev/
- **SQLAlchemy Documentation** - https://docs.sqlalchemy.org/

---

## Conclusión académica

Este proyecto implementa **7 patrones de diseño** que trabajan en armonía para crear una arquitectura robusta:

 **Mantenible**: Cambios localizados, sin efectos en cascada
 **Testeable**: Interfaces permiten mocks fáciles
 **Escalable**: Agregar funcionalidad sin modificar código existente
 **SOLID**: Cada patrón refuerza uno o más principios
 **Profesional**: Estándares de la industria aplicados

Los patrones NO son aplicados por cumplir un requisito académico, sino porque **resuelven problemas reales** en el desarrollo de software empresarial.

---

**Carpinglass SAS - MVP**
© 2025 - Documentación de Patrones de Diseño
