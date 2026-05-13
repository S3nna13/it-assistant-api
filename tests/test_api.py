"""Tests for the IT Assistant API."""

from unittest.mock import patch


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "model" in data
    assert "uptime_seconds" in data


def test_ask_empty_question(client):
    response = client.post("/ask", json={"question": ""})
    assert response.status_code == 422


def test_ask_with_context(client):
    with patch("app.llm.ask") as mock_ask:
        mock_ask.return_value = {
            "answer": "Restart the print spooler service.",
            "model": "claude-test",
            "input_tokens": 50,
            "output_tokens": 20,
            "request_id": "test-123",
            "latency_ms": 100,
        }
        response = client.post(
            "/ask",
            json={
                "question": "Printer not working",
                "context": "Windows 11, HP LaserJet",
                "category": "hardware",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert data["answer"] == "Restart the print spooler service."
        assert data["input_tokens"] == 50


def test_rate_limiting(client):
    with patch("app.llm.ask") as mock_ask:
        mock_ask.return_value = {
            "answer": "test",
            "model": "claude-test",
            "input_tokens": 1,
            "output_tokens": 1,
            "request_id": "test",
            "latency_ms": 1,
        }
        # Send requests exceeding the default limit
        for _ in range(35):
            response = client.post("/ask", json={"question": "test"})
        assert response.status_code == 429


def test_api_key_auth(client):
    with patch("app.main.settings.API_KEY", "secret123"):
        response = client.post("/ask", json={"question": "test"})
        assert response.status_code == 401

        response = client.post(
            "/ask",
            json={"question": "test"},
            headers={"X-API-Key": "secret123"},
        )
        assert response.status_code == 200
