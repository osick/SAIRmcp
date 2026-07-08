from sair_mcp.app import get_client, set_client
from sair_mcp.client import SairClient


def test_get_client_constructs_from_env_when_unset(monkeypatch):
    monkeypatch.setenv("SAIR_API_KEY", "sair_env_key")
    monkeypatch.delenv("SAIR_BASE_URL", raising=False)
    set_client(None)
    try:
        client = get_client()
        assert isinstance(client, SairClient)
        assert client.base_url == "https://api.sair.foundation/api/public/v1"
        assert get_client() is client
    finally:
        set_client(None)
