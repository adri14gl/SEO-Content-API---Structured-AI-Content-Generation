"""Modelos del endpoint de generación de artículos SEO."""

from typing import Literal

from pydantic import BaseModel, Field


class ArticleRequest(BaseModel):
    """Datos necesarios para generar un artículo optimizado para SEO."""

    main_keyword: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Keyword principal que debe posicionar el artículo.",
        examples=["inteligencia artificial para empresas"],
    )
    secondary_keywords: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="Keywords secundarias que se integrarán de forma natural.",
        examples=[
            [
                "automatización empresarial",
                "soluciones de IA",
                "transformación digital",
            ]
        ],
    )
    word_count: int = Field(
        default=1200,
        ge=300,
        le=5000,
        description="Número aproximado de palabras del artículo.",
        examples=[1200],
    )
    tone: str = Field(
        default="professional",
        min_length=2,
        max_length=50,
        description="Tono con el que se generará el artículo.",
        examples=["professional"],
    )


class ArticleSection(BaseModel):
    """Sección del artículo representada mediante un encabezado H2 o H3."""

    heading_level: Literal["H2", "H3"] = Field(
        ...,
        description="Nivel jerárquico del encabezado.",
        examples=["H2"],
    )
    title: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Título de la sección.",
        examples=["Beneficios de la inteligencia artificial en empresas"],
    )
    content: str = Field(
        ...,
        min_length=20,
        description="Contenido desarrollado de la sección.",
    )


class ArticleResponse(BaseModel):
    """Artículo SEO completo generado por el modelo de IA."""

    title: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Título principal H1 del artículo.",
        examples=["Inteligencia artificial para empresas: guía completa"],
    )
    sections: list[ArticleSection] = Field(
        ...,
        min_length=1,
        description="Secciones H2 y H3 que forman el cuerpo del artículo.",
    )
    keyword_density: float = Field(
        ...,
        ge=0,
        le=100,
        description="Densidad de la keyword principal expresada como porcentaje.",
        examples=[1.5],
    )
    call_to_actions: list[str] = Field(
        default_factory=list,
        min_length=1,
        max_length=10,
        description="Llamadas a la acción relacionadas con el artículo.",
        examples=[
            [
                "Solicita una evaluación personalizada.",
                "Descubre cómo aplicar IA en tu empresa.",
            ]
        ],
    )