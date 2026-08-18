"""Endpoint POST /api/social/summaries."""

from fastapi import APIRouter, HTTPException

from app.models.social import SocialRequest, SocialResponse
from app.services import seo_service

router = APIRouter(prefix="/api/social", tags=["social"])


@router.post("/summaries", response_model=SocialResponse)
def generate_social(request: SocialRequest) -> SocialResponse:
    try:
        return seo_service.generate_social(request)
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
