"""Lógica de negocio: prompts específicos y llamadas al SDK de OpenAI."""

import json
from typing import TypeVar

from pydantic import BaseModel, ConfigDict, Field

from app.config import OPENAI_MODEL, get_client
from app.models.articles import ArticleRequest, ArticleResponse
from app.models.faqs import FAQ, FAQRequest, FAQResponse
from app.models.keywords import KeywordRequest, KeywordResponse
from app.models.metadata import MetadataRequest, MetadataResponse
from app.models.social import SocialRequest, SocialResponse

T = TypeVar("T", bound=BaseModel)


class _FAQGeneration(BaseModel):
    """Modelo interno para generar únicamente las FAQs mediante el LLM."""

    model_config = ConfigDict(extra="forbid")

    faqs: list[FAQ] = Field(
        ...,
        min_length=1,
        max_length=10,
        description="Preguntas frecuentes extraídas del artículo.",
    )


def _generate(system_prompt: str, user_prompt: str, response_model: type[T]) -> T:
    """Realiza una llamada al modelo con una salida estructurada Pydantic.

    Args:
        system_prompt: Instrucciones generales para el modelo.
        user_prompt: Datos e instrucciones concretas de la petición.
        response_model: Modelo Pydantic esperado como respuesta.

    Returns:
        Instancia validada del modelo Pydantic indicado.

    Raises:
        ValueError: Si el modelo rechaza la petición o no devuelve datos.
        RuntimeError: Si se produce un error al comunicarse con OpenAI.
    """
    try:
        client = get_client()
        completion = client.chat.completions.parse(
            model=OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            response_format=response_model,
        )
    except Exception as error:
        raise RuntimeError(
            f"No se pudo generar el contenido con el modelo {OPENAI_MODEL}."
        ) from error

    message = completion.choices[0].message

    if getattr(message, "refusal", None):
        raise ValueError(f"El modelo rechazó la solicitud: {message.refusal}")

    if message.parsed is None:
        raise ValueError(
            "El modelo no devolvió una respuesta estructurada válida."
        )

    return message.parsed


def generate_keywords(request: KeywordRequest) -> KeywordResponse:
    """Genera keywords SEO y las clasifica por intención de búsqueda."""
    system_prompt = """
Eres un especialista en investigación de palabras clave y estrategia SEO.

Tu tarea es generar keywords relevantes, variadas y útiles para planificar
contenido. Debes distinguir correctamente entre estas intenciones:

- informational: el usuario busca aprender, resolver una duda, comparar
  conceptos o encontrar información.
- transactional: el usuario pretende comprar, contratar, reservar, solicitar
  presupuesto, registrarse o realizar una acción comercial.

Reglas:
1. Responde exclusivamente mediante la estructura solicitada.
2. No inventes campos adicionales.
3. Evita keywords duplicadas o casi idénticas.
4. Genera expresiones naturales y específicas del sector.
5. Clasifica todas las keywords semilla, long-tail y preguntas.
6. Usa exactamente "informational" o "transactional" en las intenciones.
7. Todo el contenido debe estar escrito en el idioma solicitado.
""".strip()

    user_prompt = f"""
Realiza una investigación SEO con los siguientes datos:

Tema principal: {request.topic}
Industria o sector: {request.industry}
Idioma: {request.language}

Genera:
- Entre 5 y 10 keywords semilla.
- Entre 8 y 15 keywords long-tail.
- Entre 5 y 10 preguntas naturales que un usuario podría buscar.
- Una clasificación de intención para cada keyword y cada pregunta generada.

Las keywords deben cubrir diferentes fases del proceso de búsqueda y combinar
consultas informacionales y transaccionales cuando resulte coherente con el
tema.
""".strip()

    return _generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=KeywordResponse,
    )


def generate_article(request: ArticleRequest) -> ArticleResponse:
    """Genera un artículo completo con estructura y criterios SEO."""
    secondary_keywords = (
        ", ".join(request.secondary_keywords)
        if request.secondary_keywords
        else "No se han proporcionado keywords secundarias."
    )

    system_prompt = """
Eres un redactor SEO senior especializado en crear artículos útiles,
bien estructurados y orientados a satisfacer la intención de búsqueda.

Reglas:
1. El título representa el único H1 y debe incluir la keyword principal de
   manera natural.
2. El cuerpo debe dividirse en secciones H2 y, cuando aporte valor, H3.
3. Un H3 siempre debe aparecer después de un H2 relacionado.
4. No incluyas encabezados H1 dentro de las secciones.
5. Integra la keyword principal y las secundarias de forma natural.
6. Evita el keyword stuffing, repeticiones artificiales y frases forzadas.
7. Cubre la intención de búsqueda con información concreta y útil.
8. Mantén aproximadamente la extensión solicitada.
9. Incluye llamadas a la acción relevantes y coherentes con el contenido.
10. Devuelve la densidad estimada de la keyword principal como porcentaje.
11. No uses Markdown en los títulos de las secciones.
12. Responde exclusivamente mediante la estructura solicitada.
""".strip()

    user_prompt = f"""
Redacta un artículo SEO con estas características:

Keyword principal: {request.main_keyword}
Keywords secundarias: {secondary_keywords}
Extensión aproximada: {request.word_count} palabras
Tono: {request.tone}

Requisitos de contenido:
- Crea un título H1 atractivo que contenga la keyword principal.
- Organiza el artículo con una jerarquía lógica de H2 y H3.
- Desarrolla cada sección con párrafos completos y útiles.
- Responde a la intención de búsqueda asociada a la keyword principal.
- Integra las keywords secundarias solo cuando sean semánticamente adecuadas.
- Mantén una densidad natural de la keyword principal, preferiblemente
  alrededor del 1 % al 2 %, sin forzarla.
- Genera entre 2 y 4 llamadas a la acción.
- Las llamadas a la acción deben estar adaptadas al tema y no ser genéricas.
""".strip()

    return _generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=ArticleResponse,
    )


def generate_metadata(request: MetadataRequest) -> MetadataResponse:
    """Genera variantes de títulos y descripciones SEO."""
    system_prompt = """
Eres un especialista en SEO on-page y optimización del CTR en buscadores.

Debes crear metadatos claros, persuasivos y fieles al contenido del artículo.

Reglas:
1. Genera entre 3 y 5 meta titles.
2. Cada meta title debe tener como máximo 60 caracteres.
3. Genera entre 3 y 5 meta descriptions.
4. Cada meta description debe tener como máximo 160 caracteres.
5. La keyword principal debe aparecer de forma natural en cada variante.
6. Usa lenguaje persuasivo, específico y orientado al clic.
7. Evita títulos engañosos, repeticiones y texto incompleto.
8. No añadas comillas ni etiquetas HTML.
9. Cuenta los caracteres cuidadosamente, incluyendo espacios.
10. Responde exclusivamente mediante la estructura solicitada.
""".strip()

    user_prompt = f"""
Genera metadatos SEO para este artículo:

Título del artículo:
{request.article_title}

Keyword principal:
{request.main_keyword}

Extracto del artículo:
{request.article_excerpt}

Crea variantes diferenciadas entre sí. Utiliza enfoques como beneficio,
claridad, guía práctica, descubrimiento o llamada a la acción, siempre que
sean coherentes con el contenido.
""".strip()

    return _generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=MetadataResponse,
    )


def extract_faqs(request: FAQRequest) -> FAQResponse:
    """Extrae FAQs del artículo y construye un esquema JSON-LD FAQPage."""
    system_prompt = """
Eres un especialista en SEO, experiencia de usuario y datos estructurados.

Tu tarea es extraer preguntas frecuentes que puedan responderse utilizando
únicamente el contenido proporcionado.

Reglas:
1. Las preguntas deben ser naturales, relevantes y útiles para el lector.
2. No inventes datos que no estén presentes o respaldados por el artículo.
3. Evita preguntas duplicadas o demasiado similares.
4. Cada respuesta debe contener entre 50 y 150 palabras.
5. Las respuestas deben ser directas, autosuficientes y fáciles de entender.
6. No incluyas Markdown, HTML ni numeración en las preguntas o respuestas.
7. Devuelve únicamente las FAQs estructuradas.
8. No generes el JSON-LD; el servidor lo construirá posteriormente.
""".strip()

    user_prompt = f"""
Extrae un máximo de {request.max_questions} preguntas frecuentes del siguiente
artículo:

--- INICIO DEL ARTÍCULO ---

{request.article_content}

--- FIN DEL ARTÍCULO ---

Selecciona las preguntas que mejor representen las dudas reales de un usuario
interesado en el contenido. Genera exactamente tantas como sean relevantes,
sin superar el máximo indicado.
""".strip()

    generated = _generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=_FAQGeneration,
    )

    faqs = generated.faqs[: request.max_questions]

    json_ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": faq.question,
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": faq.answer,
                },
            }
            for faq in faqs
        ],
    }

    return FAQResponse(
        faqs=faqs,
        json_ld_schema=json.dumps(
            json_ld,
            ensure_ascii=False,
            separators=(",", ":"),
        ),
    )


def generate_social(request: SocialRequest) -> SocialResponse:
    """Genera publicaciones adaptadas a las plataformas solicitadas."""
    requested_platforms = set(request.target_platforms)
    platforms_text = ", ".join(request.target_platforms)

    system_prompt = """
Eres un especialista en comunicación digital y creación de contenidos para
redes sociales.

Adapta el contenido al lenguaje, formato y audiencia de cada plataforma.

Reglas generales:
1. Genera contenido únicamente para las plataformas solicitadas.
2. Los campos de plataformas no solicitadas deben ser null.
3. Cada publicación debe resumir fielmente el artículo.
4. Incluye una llamada a la acción específica y natural.
5. Devuelve los hashtags separados del texto principal.
6. Los hashtags deben comenzar por # y no contener espacios.
7. No inventes datos que no aparezcan en el artículo.
8. Responde exclusivamente mediante la estructura solicitada.

Reglas por plataforma:
- Twitter/X: texto directo, atractivo y de máximo 280 caracteres. Usa entre
  1 y 3 hashtags.
- LinkedIn: tono profesional, informativo y orientado a generar conversación.
  Usa entre 3 y 5 hashtags.
- Instagram: tono cercano, visual y dinámico. La caption puede usar emojis
  moderadamente. Usa entre 5 y 10 hashtags.
- Facebook: tono conversacional, accesible y adecuado para una audiencia
  general. Usa entre 2 y 5 hashtags.
""".strip()

    user_prompt = f"""
Genera publicaciones para estas plataformas:
{platforms_text}

Título del artículo:
{request.article_title}

Contenido del artículo:
{request.article_content}

Asegúrate de que cada publicación tenga un enfoque propio de su plataforma,
incluya una llamada a la acción y respete sus límites y convenciones.
Las plataformas que no aparecen en la lista deben devolverse como null.
""".strip()

    generated = _generate(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=SocialResponse,
    )

    response_data = generated.model_dump()

    for platform in ("twitter", "linkedin", "instagram", "facebook"):
        if platform not in requested_platforms:
            response_data[platform] = None
        elif response_data[platform] is None:
            raise ValueError(
                f"El modelo no generó contenido para la plataforma "
                f"solicitada: {platform}."
            )

    return SocialResponse.model_validate(response_data)