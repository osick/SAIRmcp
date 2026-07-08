import pytest

from sair_mcp.config import DEFAULT_BASE_URL, get_settings


def test_get_settings_reads_api_key_from_env(monkeypatch):
    monkeypatch.setenv("SAIR_API_KEY", "sair_test_key")
    monkeypatch.delenv("SAIR_BASE_URL", raising=False)
    settings = get_settings()
    assert settings.api_key == "sair_test_key"
    assert settings.base_url == DEFAULT_BASE_URL


def test_get_settings_honors_base_url_override(monkeypatch):
    monkeypatch.setenv("SAIR_API_KEY", "sair_test_key")
    monkeypatch.setenv("SAIR_BASE_URL", "http://localhost:9999/api/public/v1")
    settings = get_settings()
    assert settings.base_url == "http://localhost:9999/api/public/v1"


def test_get_settings_raises_without_api_key(monkeypatch):
    monkeypatch.delenv("SAIR_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="SAIR_API_KEY"):
        get_settings()
