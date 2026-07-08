import json

import httpx
import pytest
import respx

from sair_mcp import server  # noqa: F401  (imports all tool modules, registers them)
from sair_mcp.app import mcp, set_client
from sair_mcp.client import SairClient

BASE_URL = "https://sair.test/api/public/v1"

EXPECTED_TOOL_COUNT = 48


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.mark.anyio
async def test_all_tools_are_registered():
    tools = await mcp.list_tools()
    names = {t.name for t in tools}
    assert len(tools) == EXPECTED_TOOL_COUNT, sorted(names)
    assert "get_me" in names
    assert "submit_competition_entry" in names
    assert "stream_playground_run_events" in names
    assert "get_contributor_network_item_benchmark" in names


@pytest.mark.anyio
@respx.mock
async def test_get_me_round_trips_through_mcp_protocol():
    c = SairClient(api_key="test_key", base_url=BASE_URL)
    set_client(c)
    try:
        respx.get(f"{BASE_URL}/me").mock(
            return_value=httpx.Response(
                200,
                json={
                    "ok": True,
                    "data": {"key": {"id": "key_1", "scopes": []}, "owner": {"sairId": "U-1", "email": "a@b.com"}},
                },
            )
        )
        result = await mcp.call_tool("get_me", {})
        payload = json.loads(result[0].text)
        assert payload["owner"]["sairId"] == "U-1"
    finally:
        set_client(None)
        c.close()
