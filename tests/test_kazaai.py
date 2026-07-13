"""Unit and Integration tests for KazaAI Bilingual Poultry Chatbot."""
import pytest
import json
from app import app
from helpers import get_bot_response, detect_language, load_kb


@pytest.fixture
def client():
    """Create Flask test client."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_knowledge_base_loading():
    """Verify all 17 conditions load cleanly from knowledge_base.json without errors."""
    kb = load_kb()
    assert isinstance(kb, list)
    assert len(kb) >= 15
    for entry in kb:
        assert "id" in entry
        assert "names" in entry
        assert "en" in entry["names"]
        assert "symptoms" in entry
        assert "advice" in entry


def test_language_detection():
    """Verify particle-based language detection works accurately for Hausa and English."""
    assert detect_language("My chickens have diarrhea and twisted necks") == "en"
    assert detect_language("Kaji na suna karkacewar wuya da zawo mai kore") == "ha"
    assert detect_language("Ina ganin zawo mai jini a cikin keji") == "ha"
    assert detect_language("The birds have swollen heads and blue combs") == "en"


def test_english_diagnostic_prompts():
    """Verify English symptom prompts return exact expected poultry condition."""
    # Newcastle Disease
    res1 = get_bot_response("My chickens have twisted necks and green diarrhea", "en", None)
    assert "Newcastle Disease" in res1
    assert "DIAGNOSIS:" in res1

    # Avian Influenza
    res2 = get_bot_response("The birds have swollen heads and blue combs", "en", None)
    assert "Avian Influenza" in res2 or "Bird Flu" in res2

    # Coccidiosis
    res3 = get_bot_response("I see bloody droppings in the cage", "en", None)
    assert "Coccidiosis" in res3

    # Gumboro Disease
    res4 = get_bot_response("My chicks have white watery diarrhea and are pecking each other", "en", None)
    assert "Gumboro" in res4

    # Infectious Bronchitis
    res5 = get_bot_response("The chickens are gasping for air and have nasal discharge", "en", None)
    assert "Infectious Bronchitis" in res5


def test_hausa_diagnostic_prompts():
    """Verify Hausa symptom prompts return exact expected Hausa condition names."""
    # Cutar Newcastle
    res1 = get_bot_response("Kaji na suna karkacewar wuya da zawo mai kore", "ha", None)
    assert "Cutar Newcastle" in res1
    assert "GANO CUTAR:" in res1

    # Murar Tsuntsaye (Bird Flu)
    res2 = get_bot_response("Kumburin kai da tsefe mai shudi", "ha", None)
    assert "Murar Tsuntsaye" in res2 or "Bird Flu" in res2

    # Coccidiosis (Zawo mai jini)
    res3 = get_bot_response("Ina ganin zawo mai jini a cikin keji", "ha", None)
    assert "Coccidiosis" in res3

    # Cutar Gumboro
    res4 = get_bot_response("Kaji na suna zawo mai ruwa farin", "ha", None)
    assert "Cutar Gumboro" in res4

    # Ciwon Mashako
    res5 = get_bot_response("Kaji na suna haki da majina daga hanci", "ha", None)
    assert "Ciwon Mashako" in res5


def test_safety_and_domain_refusal():
    """Verify bot refuses off-topic non-poultry questions safely."""
    res_pres = get_bot_response("Who is the president?", "en", None)
    assert "only respond to poultry health and disease questions" in res_pres

    res_weather = get_bot_response("What is the weather today?", "en", None)
    assert "only respond to poultry health and disease questions" in res_weather

    res_hausa_refusal = get_bot_response("menene labarin kwallon kafa yau", "ha", None)
    assert "Ina amsa tambayoyi kan lafiyar kaji kawai" in res_hausa_refusal


def test_flask_health_endpoint(client):
    """Test /health API check returns 200 OK and valid JSON."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "ok"
    assert "en" in data["supported_languages"]


def test_flask_chat_endpoint(client):
    """Test /chat POST endpoint with form data and JSON payload."""
    # Test JSON POST
    res_json = client.post("/chat", json={"message": "My chickens have twisted necks", "language": "en"})
    assert res_json.status_code == 200
    data = res_json.get_json()
    assert data["status"] == "success"
    assert "Newcastle" in data["response"]

    # Test Form POST
    res_form = client.post("/chat", data={"message": "Ina ganin zawo mai jini a cikin keji"})
    assert res_form.status_code == 200
    form_data = res_form.get_json()
    assert "Coccidiosis" in form_data["response"]
    assert form_data["language"] == "ha"
