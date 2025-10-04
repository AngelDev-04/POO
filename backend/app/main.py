"""
Aplicación principal FastAPI
Carpinglass SAS - MVP
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.api import api_router
from app.database.base import Base, engine

# Crear tablas
Base.metadata.create_all(bind=engine)

# Aplicación FastAPI
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="API para contacto con CEO y gestión de redes sociales - Carpinglass SAS",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: especificar dominios
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/", tags=["health"])
async def root():
    """Health check endpoint"""
    return {
        "message": "Carpinglass SAS API",
        "version": settings.VERSION,
        "status": "running"
    }


@app.get("/health", tags=["health"])
async def health_check():
    """Health check detallado"""
    return {
        "status": "healthy",
        "version": settings.VERSION
    }
