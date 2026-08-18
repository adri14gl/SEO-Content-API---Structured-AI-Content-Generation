"""Modelos del endpoint de generación de keywords."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class KeywordRequest(BaseModel):
    """Datos necesarios para generar keywords relacionadas con un tema."""

    topic: str = Field(
        ...,
        min_length=2,
        max_length=150,
        description="Tema principal sobre el que se generarán las keywords.",
        examples=["inteligencia artificial para empresas"],
    )
    industry: str = Field(
        default="general",
        min_length=2,
        max_length=100,
        description="Industria o sector al que pertenece el contenido.",
        examples=["tecnología"],
    )
    language: str = Field(
        default="es",
        min_length=2,
        max_length=20,
        description="Idioma en el que se generarán las keywords.",
        examples=["es"],
    )


class KeywordIntent(BaseModel):
    """Clasificación de la intención de búsqueda de una keyword."""

    model_config = ConfigDict(extra="forbid")

    keyword: str = Field(
        ...,
        min_length=2,
        max_length=250,
        description="Keyword cuya intención de búsqueda se clasifica.",
        examples=["qué es la inteligencia artificial"],
    )
    intent: Literal["informational", "transactional"] = Field(
        ...,
        description=(
            "Intención de búsqueda: informational para consultas orientadas "
            "a obtener información y transactional para consultas orientadas "
            "a realizar una acción o contratación."
        ),
        examples=["informational"],
    )


class KeywordResponse(BaseModel):
    """Keywords generadas y clasificadas por intención de búsqueda."""

    model_config = ConfigDict(extra="forbid")

    seed_keywords: list[str] = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Keywords semilla generales relacionadas con el tema.",
        examples=[
            [
                "inteligencia artificial",
                "automatización empresarial",
                "soluciones de IA",
            ]
        ],
    )
    long_tail_keywords: list[str] = Field(
        ...,
        min_length=1,
        max_length=30,
        description="Keywords long-tail más específicas y detalladas.",
        examples=[
            [
                "cómo implementar inteligencia artificial en una empresa",
                "soluciones de inteligencia artificial para pymes",
            ]
        ],
    )
    questions: list[str] = Field(
        ...,
        min_length=1,
        max_length=20,
        description="Preguntas naturales relacionadas con el tema principal.",
        examples=[
            [
                "¿Qué beneficios aporta la inteligencia artificial a una empresa?",
                "¿Cuánto cuesta implementar una solución de IA?",
            ]
        ],
    )
    intent_classification: list[KeywordIntent] = Field(
        ...,
        min_length=1,
        description="Clasificación de cada keyword según su intención de búsqueda.",
    )