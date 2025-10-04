"""
Router principal de API v1
"""
from fastapi import APIRouter
from app.api.v1.endpoints import contacts, socials

api_router = APIRouter()

api_router.include_router(
    contacts.router,
    tags=["contacts"]
)

api_router.include_router(
    socials.router,
    tags=["social-media"]
)
