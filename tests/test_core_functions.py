import json
import os
from app import app, ai_hint


# -------------------------------------------------
# KF1 – Benutzerzugang
# -------------------------------------------------
def test_login_page_accessible():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b"CardFlow" in response.data


# -------------------------------------------------
# KF2 – Lernsets verwalten
# -------------------------------------------------
def test_create_learnset():
    client = app.test_client()
    response = client.post(
        "/create-set",
        data={"name": "TestLernset"},
        follow_redirects=True
    )
    assert response.status_code == 200
    assert b"TestLernset" in response.data


# -------------------------------------------------
# KF3 – Synchronisation / Persistenz
# -------------------------------------------------
def test_data_persistence():
    assert os.path.exists("data.json")

    with open("data.json", encoding="utf-8") as f:
        data = json.load(f)

    assert "sets" in data
    assert isinstance(data["sets"], list)


# -------------------------------------------------
# KF4 – Spiel / Quiz
# -------------------------------------------------
def test_quiz_correct_answer():
    client = app.test_client()
    response = client.post(
        "/quiz",
        json={
            "question": "Was ist 2 + 2?",
            "answer": "4"
        }
    )

    assert response.status_code == 200
    assert response.json["correct"] is True


# -------------------------------------------------
# KF5 – KI-Unterstützung (Mock)
# -------------------------------------------------
def test_ai_hint_generation():
    hint = ai_hint("Was ist künstliche Intelligenz?")
    assert isinstance(hint, str)
    assert "Hinweis" in hint
