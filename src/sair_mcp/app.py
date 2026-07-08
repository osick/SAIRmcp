from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .client import SairClient
from .config import get_settings

mcp = FastMCP("sair")

_client: SairClient | None = None


def get_client() -> SairClient:
    """Return the process-wide SairClient, constructing it from env on first use."""
    global _client
    if _client is None:
        settings = get_settings()
        _client = SairClient(api_key=settings.api_key, base_url=settings.base_url)
    return _client


def set_client(client: SairClient | None) -> None:
    """Test hook: override (or clear) the process-wide client."""
    global _client
    _client = client
