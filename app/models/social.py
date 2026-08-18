"""Modelos del endpoint de resúmenes para redes sociales."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

TWITTER_MAX = 280

SocialPlatform = Literal[
    "twitter",
    "linkedin",
    "instagram",
    "facebook",
]


class SocialRequest(BaseModel):
    """Datos necesarios para generar contenido para redes sociales."""

    model_config = ConfigDict(extra="forbid")

    article_title: str = Field(
        ...,
        min_length=2,
        max_length=200,
        description="Título del artículo que se adaptará a redes sociales.",
    )
    article_content: str = Field(
        ...,
        min_length=50,
        description="Contenido utilizado para generar las publicaciones.",
    )
    target_platforms: list[SocialPlatform] = Field(
        default_factory=lambda: [
            "twitter",
            "linkedin",
            "instagram",
            "facebook",
        ],
        min_length=1,
        max_length=4,
        description="Plataformas para las que se generará contenido.",
    )

    @field_validator("target_platforms")
    @classmethod
    def remove_duplicate_platforms(
        cls,
        platforms: list[SocialPlatform],
    ) -> list[SocialPlatform]:
        """Elimina plataformas duplicadas conservando su orden."""

        return list(dict.fromkeys(platforms))


class TwitterContent(BaseModel):
    """Contenido adaptado a Twitter/X."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        min_length=1,
        description="Texto de la publicación.",
    )
    hashtags: list[str] = Field(
        default_factory=list,
        max_length=5,
        description="Hashtags relevantes para Twitter/X.",
    )

    @field_validator("text")
    @classmethod
    def truncate_twitter_text(cls, value: str) -> str:
        """Trunca el texto para que no supere los 280 caracteres."""

        cleaned_value = value.strip()

        if len(cleaned_value) <= TWITTER_MAX:
            return cleaned_value

        return cleaned_value[: TWITTER_MAX - 1].rstrip() + "…"


class LinkedInContent(BaseModel):
    """Contenido profesional adaptado a LinkedIn."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        min_length=1,
        max_length=3000,
        description="Texto profesional para LinkedIn.",
    )
    hashtags: list[str] = Field(
        default_factory=list,
        max_length=10,
        description="Hashtags profesionales relacionados.",
    )


class InstagramContent(BaseModel):
    """Contenido cercano y visual adaptado a Instagram."""

    model_config = ConfigDict(extra="forbid")

    caption: str = Field(
        ...,
        min_length=1,
        max_length=2200,
        description="Pie de publicación para Instagram.",
    )
    hashtags: list[str] = Field(
        default_factory=list,
        max_length=30,
        description="Hashtags relevantes para Instagram.",
    )


class FacebookContent(BaseModel):
    """Contenido conversacional adaptado a Facebook."""

    model_config = ConfigDict(extra="forbid")

    text: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Texto adaptado a Facebook.",
    )
    hashtags: list[str] = Field(
        default_factory=list,
        max_length=10,
        description="Hashtags relacionados con la publicación.",
    )


class SocialResponse(BaseModel):
    """Contenido generado para las plataformas solicitadas."""

    model_config = ConfigDict(extra="forbid")

    twitter: TwitterContent | None = None
    linkedin: LinkedInContent | None = None
    instagram: InstagramContent | None = None
    facebook: FacebookContent | None = None