"""
Integration test — webhook endpoint smoke test.
Uses FastAPI TestClient with mocked Firestore and WhatsApp channel.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from unittest.mock import AsyncMock, patch

import pytest
from fastapi.testclient import TestClient

# Set required env vars before importing the app
import os
os.environ.setdefault("ANTHROPIC_API_KEY", "sk-ant-test")
os.environ.setdefault("WHATSAPP_VERIFY_TOKEN", "test_verify_token")
os.environ.setdefault("WHATSAPP_APP_SECRET", "test_app_secret")
os.environ.setdefault("FIREBASE_SERVICE_ACCOUNT_PATH", "")
os.environ.setdefault("FIREBASE_PROJECT_ID", "aifbar-test")


def _make_signature(body: bytes, secret: str = "test_app_secret") -> str:
    digest = hmac.new(secret.encode(), msg=body, digestmod=hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _make_whatsapp_payload(phone_number_id: str, from_phone: str, text: str) -> dict:
    return {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "changes": [
                    {
                        "value": {
                            "metadata": {"phone_number_id": phone_number_id},
                            "contacts": [
                                {"wa_id": from_phone, "profile": {"name": "Test User"}}
                            ],
                            "messages": [
                                {
                                    "from": from_phone,
                                    "type": "text",
                                    "text": {"body": text},
                                }
                            ],
                        }
                    }
                ]
            }
        ],
    }


@pytest.fixture
def client():
    with (
        patch("app.db.firestore.init_firestore"),
        patch("app.db.firestore.get_db"),
    ):
        from app.main import create_app
        test_app = create_app()
        with TestClient(test_app) as c:
            yield c


def test_webhook_verification(client):
    """GET request with correct verify_token should return the challenge."""
    resp = client.get(
        "/api/v1/webhook/whatsapp",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "test_verify_token",
            "hub.challenge": "abc123",
        },
    )
    assert resp.status_code == 200
    assert resp.text == "abc123"


def test_webhook_verification_wrong_token(client):
    resp = client.get(
        "/api/v1/webhook/whatsapp",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "WRONG_TOKEN",
            "hub.challenge": "abc123",
        },
    )
    assert resp.status_code == 403


def test_webhook_invalid_signature(client):
    payload = json.dumps({"object": "whatsapp_business_account"}).encode()
    resp = client.post(
        "/api/v1/webhook/whatsapp",
        content=payload,
        headers={"x-hub-signature-256": "sha256=invalidsig"},
    )
    assert resp.status_code == 403


def test_webhook_valid_delivery_receipt_returns_ok(client):
    """Non-message events (no 'messages' key) should return 200 immediately."""
    payload = json.dumps(
        {"object": "whatsapp_business_account", "entry": []}
    ).encode()
    sig = _make_signature(payload)
    resp = client.post(
        "/api/v1/webhook/whatsapp",
        content=payload,
        headers={"x-hub-signature-256": sig, "content-type": "application/json"},
    )
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
