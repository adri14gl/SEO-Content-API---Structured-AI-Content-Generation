"""Endpoint POST /api/metadata/generate."""

from fastapi import APIRouter, HTTPException

from app.models.metadata import MetadataRequest, MetadataResponse
from app.services import seo_service

router = APIRouter(prefix="/api/metadata", tags=["metadata"])


@router.post("/generate", response_model=MetadataResponse)
def generate_metadata(request: MetadataRequest) -> MetadataResponse:
    try:
        return seo_service.generate_metadata(request)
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
