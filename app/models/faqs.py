"""Modelos del endpoint de extracción de FAQs con esquema JSON-LD."""

import json

from pydantic import BaseModel, Field, field_validator


class FAQRequest(BaseModel):
    """Datos necesarios para extraer FAQs de un artículo."""

    article_content: str = Field(
        ...,
        min_length=100,
        description="Contenido completo del artículo del que se extraerán las FAQs.",
    )
    max_questions: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Número máximo de preguntas frecuentes que se generarán.",
        examples=[5],
    )


class FAQ(BaseModel):
    """Pregunta frecuente y su respuesta asociada."""

    question: str = Field(
        ...,
        min_length=5,
        max_length=250,
        description="Pregunta relevante basada en el contenido del artículo.",
        examples=["¿Qué beneficios aporta la inteligencia artificial a una empresa?"],
    )
    answer: str = Field(
        ...,
        description="Respuesta concisa de entre 50 y 150 palabras.",
    )

    @field_validator("answer")
    @classmethod
    def validate_answer_word_count(cls, value: str) -> str:
        """Comprueba que la respuesta tenga entre 50 y 150 palabras."""

        cleaned_value = value.strip()
        word_count = len(cleaned_value.split())

        if not 50 <= word_count <= 150:
            raise ValueError(
                "La respuesta debe contener entre 50 y 150 palabras. "
                f"Actualmente contiene {word_count}."
            )

        return cleaned_value


class FAQResponse(BaseModel):
    """FAQs generadas y esquema JSON-LD listo para utilizar."""

    faqs: list[FAQ] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Listado de preguntas frecuentes extraídas del artículo.",
    )
    json_ld_schema: str = Field(
        ...,
        min_length=2,
        description="Esquema JSON-LD FAQPage serializado como una cadena JSON válida.",
        examples=[
            (
                '{"@context":"https://schema.org","@type":"FAQPage",'
                '"mainEntity":[]}'
            )
        ],
    )

    @field_validator("json_ld_schema")
    @classmethod
    def validate_json_ld_schema(cls, value: str) -> str:
        """Comprueba que el JSON-LD es un objeto FAQPage válido."""

        try:
            schema = json.loads(value)
        except json.JSONDecodeError as error:
            raise ValueError("json_ld_schema debe contener JSON válido.") from error

        if not isinstance(schema, dict) or schema.get("@type") != "FAQPage":
            raise ValueError("json_ld_schema debe representar una FAQPage.")

        return value.strip()