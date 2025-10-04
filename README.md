# Carpinglass SAS - MVP Contacto CEO

MVP minimalista estilo Apple para contacto directo con el CEO Andrés Carpintero y visualización de redes sociales de Carpinglass SAS.

##  Arquitectura del Proyecto

### **Backend - FastAPI + PostgreSQL**
Implementación basada en principios SOLID con múltiples patrones de diseño.

### **Frontend - HTML/CSS/JS**
Diseño minimalista inspirado en Apple con paleta blanca y gris neutro.

---

##  Patrones de Diseño Implementados

### 1. **Singleton Pattern**
- **Ubicación**: `backend/app/core/config.py`
- **Motivo**: Garantizar una única instancia de configuración en toda la aplicación
- **Principio SOLID**: Single Responsibility Principle - Gestiona únicamente la configuración

### 2. **Repository Pattern**
- **Ubicación**:
  - `backend/app/repositories/contact_repository.py`
  - `backend/app/repositories/social_repository.py`
- **Motivo**: Abstraer la lógica de acceso a datos, permitiendo cambiar la implementación sin afectar servicios
- **Principio SOLID**:
  - Single Responsibility: Solo maneja persistencia
  - Open/Closed: Abierto a extensión, cerrado a modificación
  - Dependency Inversion: Servicios dependen de interfaces (IContactRepository)

### 3. **Factory Pattern**
- **Ubicación**: `backend/app/factories/service_factory.py`
- **Motivo**: Centralizar la creación de servicios y gestionar dependencias
- **Principio SOLID**:
  - Single Responsibility: Solo crea instancias de servicios
  - Dependency Inversion: Clientes dependen de interfaces

### 4. **Strategy Pattern**
- **Ubicación**:
  - `backend/app/repositories/social_repository.py` (diferentes fuentes de datos)
  - `backend/app/services/notification_service.py` (canales de notificación)
- **Motivo**: Permitir diferentes implementaciones intercambiables
- **Principio SOLID**:
  - Open/Closed: Nuevas estrategias sin modificar código existente
  - Liskov Substitution: Cualquier estrategia puede sustituirse

### 5. **Observer Pattern**
- **Ubicación**: `backend/app/services/notification_service.py`
- **Motivo**: Notificar eventos (nuevo contacto) sin acoplamiento fuerte
- **Principio SOLID**:
  - Open/Closed: Agregar nuevos observadores sin modificar código
  - Dependency Inversion: Dependencias sobre INotificationService

### 6. **Composite Pattern** (Bonus)
- **Ubicación**: `backend/app/services/notification_service.py` - CompositeNotificationService
- **Motivo**: Permitir múltiples notificadores simultáneos
- **Principio SOLID**: Interface Segregation - Interfaces cohesivas

### 7. **Data Transfer Object (DTO)** (Bonus)
- **Ubicación**: `backend/app/schemas/contact.py`
- **Motivo**: Separar representación de datos de lógica de negocio
- **Principio SOLID**: Dependency Inversion - Dependencias sobre abstracciones

---

##  Instalación y Ejecución

### **Prerrequisitos**
- Docker & Docker Compose instalados
- Puerto 80 (frontend) y 8000 (backend) disponibles

### **Pasos de instalación**

1. **Clonar el repositorio** (o navegar al directorio del proyecto)
```bash
cd C:\Users\USUSARIO\Proyectos\Carpinglass
```

2. **Levantar servicios con Docker Compose**
```bash
docker-compose up -d
```

3. **Verificar que los servicios estén corriendo**
```bash
docker-compose ps
```

Deberías ver:
- `carpinglass_db` - PostgreSQL (puerto 5432)
- `carpinglass_backend` - FastAPI (puerto 8000)
- `carpinglass_frontend` - Nginx (puerto 80)

4. **Acceder a la aplicación**
- **Frontend**: http://localhost
- **API Docs (Swagger)**: http://localhost:8000/docs
- **API Redoc**: http://localhost:8000/redoc

---

##  Estructura del Proyecto

```
Carpinglass/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── endpoints/
│   │   │       │   ├── contacts.py      # Endpoints de contacto
│   │   │       │   └── socials.py       # Endpoints de redes sociales
│   │   │       └── api.py               # Router principal
│   │   ├── core/
│   │   │   └── config.py                # Configuración (Singleton)
│   │   ├── database/
│   │   │   └── base.py                  # Conexión DB (Singleton)
│   │   ├── models/
│   │   │   └── contact.py               # Modelo Contact
│   │   ├── schemas/
│   │   │   └── contact.py               # DTOs (Pydantic)
│   │   ├── repositories/
│   │   │   ├── contact_repository.py    # Repository Pattern
│   │   │   └── social_repository.py     # Repository + Strategy
│   │   ├── services/
│   │   │   ├── contact_service.py       # Lógica de negocio
│   │   │   └── notification_service.py  # Observer + Strategy
│   │   ├── factories/
│   │   │   └── service_factory.py       # Factory Pattern
│   │   └── main.py                      # App FastAPI
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── index.html                       # Página principal
│   ├── styles.css                       # Estilos Apple-like
│   └── app.js                           # Lógica del frontend
├── docker-compose.yml                   # Orquestación de servicios
├── nginx.conf                           # Configuración Nginx
├── .env.example                         # Variables de entorno ejemplo
├── .gitignore
└── README.md
```

---

##  API Endpoints

### **POST /api/v1/contact**
Crear un nuevo contacto con el CEO.

**Request Body:**
```json
{
  "name": "Juan Pérez",
  "email": "juan@example.com",
  "message": "Me interesa conocer más sobre sus servicios"
}
```

**Response:**
```json
{
  "id": 1,
  "name": "Juan Pérez",
  "email": "juan@example.com",
  "message": "Me interesa conocer más sobre sus servicios",
  "created_at": "2025-10-02T10:30:00Z"
}
```

### **GET /api/v1/socials**
Obtener redes sociales de la empresa.

**Response:**
```json
[
  {
    "name": "LinkedIn",
    "url": "https://www.linkedin.com/company/carpinglass",
    "icon": "linkedin"
  },
  {
    "name": "Instagram",
    "url": "https://www.instagram.com/carpinglass",
    "icon": "instagram"
  }
]
```

### **GET /api/v1/contacts**
Listar todos los contactos (con paginación).

**Query Params:**
- `skip`: número de registros a saltar (default: 0)
- `limit`: máximo de registros (default: 100)

---

##  Características del Frontend

- **Diseño minimalista** estilo Apple
- **Paleta de colores**: Blanco, gris neutro, azul (#0071e3)
- **Tipografía**: San Francisco (sistema Apple)
- **Responsive**: Adaptable a móviles y tablets
- **Validación en tiempo real** del formulario
- **Feedback visual** al usuario (éxito/error)
- **Carga dinámica** de redes sociales desde API

---

##  Comandos Útiles

### **Ver logs de los servicios**
```bash
docker-compose logs -f
```

### **Ver logs solo del backend**
```bash
docker-compose logs -f backend
```

### **Detener servicios**
```bash
docker-compose down
```

### **Reiniciar servicios**
```bash
docker-compose restart
```

### **Reconstruir imágenes**
```bash
docker-compose up -d --build
```

### **Acceder a la base de datos**
```bash
docker exec -it carpinglass_db psql -U carpinglass -d carpinglass_db
```

### **Ver tablas en PostgreSQL**
```sql
\dt
SELECT * FROM contacts;
```

---

##  Testing

### **Probar endpoints con curl**

**Crear contacto:**
```bash
curl -X POST http://localhost:8000/api/v1/contact \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "message": "Este es un mensaje de prueba"
  }'
```

**Obtener redes sociales:**
```bash
curl http://localhost:8000/api/v1/socials
```

**Listar contactos:**
```bash
curl http://localhost:8000/api/v1/contacts
```

---

##  Principios SOLID Aplicados

### **S - Single Responsibility Principle**
- Cada clase tiene una única responsabilidad
- `ContactRepository`: Solo maneja persistencia de contactos
- `ContactService`: Solo maneja lógica de negocio

### **O - Open/Closed Principle**
- Clases abiertas a extensión, cerradas a modificación
- Nuevas estrategias de notificación sin cambiar código existente
- Nuevos repositorios sin modificar servicios

### **L - Liskov Substitution Principle**
- Cualquier implementación de `INotificationService` puede sustituirse
- Cualquier implementación de `IContactRepository` es intercambiable

### **I - Interface Segregation Principle**
- Interfaces específicas y cohesivas
- `IContactRepository` vs `ISocialMediaRepository`
- Endpoints separados por funcionalidad

### **D - Dependency Inversion Principle**
- Dependencias sobre abstracciones, no sobre implementaciones concretas
- `ContactService` depende de `IContactRepository`, no de `ContactRepository`
- Inyección de dependencias mediante `ServiceFactory`

---

##  Variables de Entorno

Crear archivo `.env` basado en `.env.example`:

```bash
DATABASE_URL=postgresql://carpinglass:carpinglass123@db:5432/carpinglass_db
PROJECT_NAME=Carpinglass SAS
VERSION=1.0.0
API_V1_STR=/api/v1
CEO_EMAIL=andres.carpintero@carpinglass.com
```

---

##  Notas Académicas

Este proyecto implementa:
-  Principios SOLID en todo el backend
-  Mínimo 7 patrones de diseño (Singleton, Repository, Factory, Strategy, Observer, Composite, DTO)
-  Comentarios explicativos en cada patrón indicando:
  - Nombre del patrón
  - Motivo de uso
  - Principio SOLID que respalda
-  Código limpio y bien documentado
-  Separación de responsabilidades
-  Arquitectura escalable y mantenible

---

##  Contacto

**CEO**: Andrés Carpintero
**Email**: andres.carpintero@carpinglass.com
**Empresa**: Carpinglass SAS

---

##  Licencia

© 2025 Carpinglass SAS. Todos los derechos reservados.
