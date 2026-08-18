"""Modelos del endpoint de generación de metadatos SEO."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class MetadataRequest(BaseModel):
    """Datos necesarios para generar metadatos SEO de un artículo."""

    article_title: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Título original del artículo.",
        examples=["Inteligencia artificial para empresas: guía completa"],
    )
    main_keyword: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="Keyword principal que debe aparecer en los metadatos.",
        examples=["inteligencia artificial para empresas"],
    )
    article_excerpt: str = Field(
        ...,
        min_length=20,
        max_length=2000,
        description=(
            "Resumen o fragmento del artículo utilizado como contexto "
            "para generar los metadatos."
        ),
        examples=[
            (
                "Descubre cómo las empresas pueden aplicar inteligencia "
                "artificial para automatizar procesos y mejorar sus resultados."
            )
        ],
    )


class MetaTitle(BaseModel):
    """Variante de título SEO con un máximo de 60 caracteres."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        min_length=1,
        max_length=60,
        description="Título SEO optimizado para mejorar el CTR.",
        examples=["Inteligencia Artificial para Empresas: Guía"],
    )

    @field_validator("text")
    @classmethod
    def clean_title(cls, value: str) -> str:
        """Elimina espacios innecesarios del título."""

        return value.strip()


class MetaDescription(BaseModel):
    """Variante de descripción SEO con un máximo de 160 caracteres."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        min_length=1,
        max_length=160,
        description=(
            "Descripción SEO persuasiva que resume el contenido "
            "e invita al usuario a acceder al artículo."
        ),
        examples=[
            (
                "Descubre cómo aplicar inteligencia artificial para empresas, "
                "automatizar procesos y mejorar resultados. Consulta la guía."
            )
        ],
    )

    @field_validator("text")
    @classmethod
    def clean_description(cls, value: str) -> str:
        """Elimina espacios innecesarios de la descripción."""

        return value.strip()


class MetadataResponse(BaseModel):
    """Variantes de metadatos SEO generadas para un artículo."""

    model_config = ConfigDict(extra="forbid")

    meta_titles: list[MetaTitle] = Field(
        ...,
        min_length=3,
        max_length=5,
        description=(
            "Entre 3 y 5 variantes de títulos SEO de un máximo "
            "de 60 caracteres."
        ),
    )
    meta_descriptions: list[MetaDescription] = Field(
        ...,
        min_length=3,
        max_length=5,
        description=(
            "Entre 3 y 5 variantes de descripciones SEO de un máximo "
            "de 160 caracteres."
        ),
    )