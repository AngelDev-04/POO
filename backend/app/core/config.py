"""
PATRÓN: Singleton
MOTIVO: Garantizar una única instancia de configuración en toda la aplicación
PRINCIPIO SOLID: Single Responsibility Principle - Gestiona únicamente la configuración
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Configuración centralizada de la aplicación"""

    DATABASE_URL: str = "postgresql://carpinglass:carpinglass123@db:5432/carpinglass_db"
    PROJECT_NAME: str = "Carpinglass SAS"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    class Config:
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    PATRÓN: Singleton (implementado vía lru_cache)
    Retorna siempre la misma instancia de configuración
    """
    return Settings()


settings = get_settings()


if __name__ == "__main__":
    
    config1 = get_settings()
    config2 = get_settings()

    print(config1 is config2)  # Verifica que ambas referencias apuntan a la misma instancia
