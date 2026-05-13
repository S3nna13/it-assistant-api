"""Test fixtures for it-assistant-api."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    """Return a FastAPI TestClient."""
    return TestClient(app)
