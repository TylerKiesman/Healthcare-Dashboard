import pytest
import datetime
from httpx import AsyncClient, ASGITransport

from app import main


def setup_auth(monkeypatch, username: bytes = b"admin:changeme"):
    """Monkeypatch auth functions and return Authorization headers for tests."""
    async def fake_get_user_by_username(username_str):
        return {"user_id": 1, "username": username_str, "password_hash": "x"}

    async def fake_verify_password(plain, hashed):
        return True

    monkeypatch.setattr(main.auth, "get_user_by_username", fake_get_user_by_username)
    monkeypatch.setattr(main.auth, "verify_password", fake_verify_password)

    import base64
    creds = base64.b64encode(username).decode()
    return {"Authorization": f"Basic {creds}"}


@pytest.mark.asyncio
async def test_get_physicians(monkeypatch):
    # Mock the CRUD function to return fake physicians
    async def fake_get_physicians(state=None, specialty=None):
        return [
            {
                "physician_id": 1,
                "npi": 1234567890,
                "first_name": "Alice",
                "last_name": "Smith",
                "specialty": "Cardiology",
                "state": "NY",
                "consent_opt_in": True,
                "preferred_channel": "sms",
            }
        ]
    monkeypatch.setattr(main.crud, "get_physicians", fake_get_physicians)

    headers = setup_auth(monkeypatch)
    transport = ASGITransport(app=main.app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=headers) as ac:
        r = await ac.get("/physicians")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert data[0]["first_name"] == "Alice"


@pytest.mark.asyncio
async def test_get_messages(monkeypatch):
    # Mock the CRUD function to return fake messages
    async def fake_get_messages(physician_id=None, start_date=None, end_date=None):
        return [
            {
                "message_id": 1,
                "physician_id": 1,
                "channel": "sms",
                "direction": "outbound",
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "message_text": "Test message",
                "campaign_id": "camp1",
                "topic": "reminder",
                "compliance_tag": "none",
                "sentiment": "neutral",
                "delivery_status": "delivered",
                "response_latency_sec": None,
            }
        ]
    monkeypatch.setattr(main.crud, "get_messages", fake_get_messages)

    headers = setup_auth(monkeypatch)
    transport = ASGITransport(app=main.app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=headers) as ac:
        r = await ac.get("/messages")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert data[0]["message_text"] == "Test message"


@pytest.mark.asyncio
async def test_classify_message(monkeypatch):
    # Mock the CRUD function to return a successful classification
    async def fake_classify_message(message_id):
        return True, ["rule_positive"]
    monkeypatch.setattr(main.crud, "classify_message", fake_classify_message)

    headers = setup_auth(monkeypatch)
    transport = ASGITransport(app=main.app)
    async with AsyncClient(transport=transport, base_url="http://test", headers=headers) as ac:
        r = await ac.post("/classify/1")
    assert r.status_code == 200
    data = r.json()
    assert data["message_id"] == 1
    assert data["triggered_rules"] == ["rule_positive"]
