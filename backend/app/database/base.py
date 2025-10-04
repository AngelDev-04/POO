"""
PATRÓN: Singleton (Database Connection)
MOTIVO: Una única conexión/pool de base de datos en toda la aplicación
PRINCIPIO SOLID: Single Responsibility - Gestiona únicamente la conexión a BD
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

# Motor de base de datos
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=True
)

# Sesión local
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos
Base = declarative_base()


def get_db():
    """
    Generador de sesión de base de datos
    Garantiza el cierre correcto de la sesión
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
