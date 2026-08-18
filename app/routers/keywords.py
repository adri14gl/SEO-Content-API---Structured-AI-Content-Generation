"""Endpoint POST /api/keywords/generate."""

from fastapi import APIRouter, HTTPException

from app.models.keywords import KeywordRequest, KeywordResponse
from app.services import seo_service

router = APIRouter(prefix="/api/keywords", tags=["keywords"])


@router.post("/generate", response_model=KeywordResponse)
def generate_keywords(request: KeywordRequest) -> KeywordResponse:
    try:
        return seo_service.generate_keywords(request)
    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail="No se pudo generar el contenido con el proveedor de IA.",
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=502,
            detail="El proveedor de IA devolvió una respuesta no válida.",
        ) from error
