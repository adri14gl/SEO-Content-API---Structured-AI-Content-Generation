"""Endpoint POST /api/articles/generate."""

from fastapi import APIRouter, HTTPException

from app.models.articles import ArticleRequest, ArticleResponse
from app.services import seo_service

router = APIRouter(prefix="/api/articles", tags=["articles"])


@router.post("/generate", response_model=ArticleResponse)
def generate_article(request: ArticleRequest) -> ArticleResponse:
    try:
        return seo_service.generate_article(request)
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
