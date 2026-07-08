import httpx
import respx

from sair_mcp.tools.account import get_me

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_get_me_returns_key_and_owner(sair_client):
    respx.get(f"{BASE_URL}/me").mock(
        return_value=httpx.Response(
            200,
            json={
                "ok": True,
                "data": {
                    "key": {"id": "key_a1b2c3d4", "name": "Local", "scopes": ["competition.read"], "expiresAt": "2026-08-01T00:00:00Z"},
                    "owner": {"sairId": "U-9f7e1c00", "email": "you@example.com"},
                },
            },
        )
    )
    result = get_me()
    assert result["key"]["id"] == "key_a1b2c3d4"
    assert result["owner"]["sairId"] == "U-9f7e1c00"
