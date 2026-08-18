"""Endpoint POST /api/faqs/extract."""

from fastapi import APIRouter, HTTPException

from app.models.faqs import FAQRequest, FAQResponse
from app.services import seo_service

router = APIRouter(prefix="/api/faqs", tags=["faqs"])


@router.post("/extract", response_model=FAQResponse)
def extract_faqs(request: FAQRequest) -> FAQResponse:
    try:
        return seo_service.extract_faqs(request)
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
