from __future__ import annotations

from ..app import get_client, mcp


@mcp.tool()
def get_me() -> dict:
    """Return the API key in use and its owner.

    Scope: none -- works with any valid key. Call this first to verify a
    key is valid and to inspect its granted scopes before calling
    scope-gated endpoints.
    """
    return get_client().get("/me")
