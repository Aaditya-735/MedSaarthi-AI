"""Shared test setup.

Gemini is never called in these tests. GOOGLE_API_KEY only has to exist so the
Settings object can be created, and the two Gemini methods are replaced with
fakes. That keeps tests free, fast, deterministic and runnable in CI.
"""

import os
import uuid

os.environ.setdefault("GOOGLE_API_KEY", "test-key")

import pytest
from fastapi.testclient import TestClient

from app.ai.gemini_client import GeminiClient
from app.main import app


@pytest.fixture(autouse=True)
def fake_gemini(monkeypatch):
    """Replace real Gemini calls; record prompts so tests can inspect them."""
    calls = []

    def fake_generate(self, prompt):
        calls.append(prompt)
        return "MOCK AI RESPONSE"

    def fake_vision(self, prompt, image_bytes):
        calls.append(prompt)
        return "MOCK IMAGE ANALYSIS"

    monkeypatch.setattr(GeminiClient, "generate_response", fake_generate)
    monkeypatch.setattr(GeminiClient, "generate_vision_response", fake_vision)
    return calls


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def session_id():
    # A fresh id per test, because conversation memory is global in-process.
    return f"test-{uuid.uuid4()}"
