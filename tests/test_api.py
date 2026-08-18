import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.main import app
from app.models.faqs import FAQResponse


client = TestClient(app)


def _faq_response_data() -> dict:
    answer = " ".join(["Esta respuesta explica el contenido disponible."] * 10)
    return {
        "faqs": [
            {
                "question": "¿Qué es esta API?",
                "answer": answer,
            }
        ],
        "json_ld_schema": (
            '{"@context":"https://schema.org",'
            '"@type":"FAQPage","mainEntity":[]}'
        ),
    }


def test_health_endpoint() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_faq_json_ld_must_be_a_faq_page() -> None:
    response = FAQResponse(**_faq_response_data())

    assert '"@type":"FAQPage"' in response.json_ld_schema


def test_faq_json_ld_rejects_invalid_json() -> None:
    data = _faq_response_data()
    data["json_ld_schema"] = "not-json"

    with pytest.raises(ValidationError):
        FAQResponse(**data)
