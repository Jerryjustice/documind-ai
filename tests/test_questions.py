
from fastapi.testclient import TestClient

from app.main import app
from app.api import questions


client = TestClient(app)


def test_question_with_relevant_documents(monkeypatch):
    """Test asking a question when relevant documents exist."""

    monkeypatch.setattr(
        questions,
        "generate_embeddings",
        lambda texts: [[0.1] * 384]
    )

    monkeypatch.setattr(
        questions,
        "search_similar_chunks",
        lambda query_embedding, n_results: [
            {
                "metadata": {
                    "document_id": "test123",
                    "filename": "networking.docx",
                    "chunk_index": 0
                },
                "text": "Wired networks use cables."
            }
        ]
    )

    monkeypatch.setattr(
        questions,
        "generate_answer",
        lambda question, context: (
            "Wired networks use physical cables."
        )
    )

    response = client.post(
        "/questions/ask",
        json={
            "question": "What are wired networks?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["answer"] == (
        "Wired networks use physical cables."
    )

    assert len(data["sources"]) == 1

    assert data["sources"][0]["filename"] == (
        "networking.docx"
    )


def test_question_without_documents(monkeypatch):
    """Test asking a question when no documents exist."""

    monkeypatch.setattr(
        questions,
        "generate_embeddings",
        lambda texts: [[0.1] * 384]
    )

    monkeypatch.setattr(
        questions,
        "search_similar_chunks",
        lambda query_embedding, n_results: []
    )

    response = client.post(
        "/questions/ask",
        json={
            "question": "What is networking?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["sources"] == []

    assert "No uploaded documents" in data["answer"]


def test_empty_question():
    """Test submitting an empty question."""

    response = client.post(
        "/questions/ask",
        json={
            "question": "   "
        }
    )

    assert response.status_code == 400


def test_question_service_error(monkeypatch):
    """Test how the API handles AI service errors."""

    monkeypatch.setattr(
        questions,
        "generate_embeddings",
        lambda texts: [[0.1] * 384]
    )

    monkeypatch.setattr(
        questions,
        "search_similar_chunks",
        lambda query_embedding, n_results: [
            {
                "metadata": {
                    "document_id": "test123",
                    "filename": "networking.docx",
                    "chunk_index": 0
                },
                "text": "Wired networks use cables."
            }
        ]
    )

    def failed_answer(question, context):
        raise RuntimeError("AI service unavailable.")

    monkeypatch.setattr(
        questions,
        "generate_answer",
        failed_answer
    )

    response = client.post(
        "/questions/ask",
        json={
            "question": "What are wired networks?"
        }
    )

    assert response.status_code == 503

    assert response.json()["detail"] == (
        "AI service unavailable."
    )
