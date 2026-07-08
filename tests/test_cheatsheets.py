import httpx
import respx

from sair_mcp.tools.cheatsheets import (
    create_cheatsheet,
    delete_cheatsheet,
    get_cheatsheet,
    list_cheatsheets,
    update_cheatsheet,
)

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_list_cheatsheets(sair_client):
    respx.get(f"{BASE_URL}/cheatsheets").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    assert list_cheatsheets() == {"items": [], "nextCursor": None}


@respx.mock
def test_get_cheatsheet(sair_client):
    respx.get(f"{BASE_URL}/cheatsheets/cs_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cs_1", "content": "body"}})
    )
    result = get_cheatsheet("cs_1")
    assert result["content"] == "body"


@respx.mock
def test_create_cheatsheet_omits_optional_field_when_absent(sair_client):
    route = respx.post(f"{BASE_URL}/cheatsheets").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cs_1"}})
    )
    create_cheatsheet(title="T", content="C")
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {"title": "T", "content": "C"}


@respx.mock
def test_create_cheatsheet_includes_source_when_given(sair_client):
    route = respx.post(f"{BASE_URL}/cheatsheets").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cs_1"}})
    )
    create_cheatsheet(title="T", content="C", source_contributor_network_item_id="cn_1")
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body["sourceContributorNetworkItemId"] == "cn_1"


@respx.mock
def test_update_cheatsheet_sends_only_provided_fields(sair_client):
    route = respx.patch(f"{BASE_URL}/cheatsheets/cs_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cs_1", "title": "New"}})
    )
    update_cheatsheet("cs_1", title="New")
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {"title": "New"}


@respx.mock
def test_update_cheatsheet_content_field(sair_client):
    route = respx.patch(f"{BASE_URL}/cheatsheets/cs_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cs_1", "content": "New body"}})
    )
    update_cheatsheet("cs_1", content="New body")
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {"content": "New body"}


@respx.mock
def test_delete_cheatsheet(sair_client):
    respx.delete(f"{BASE_URL}/cheatsheets/cs_1").mock(return_value=httpx.Response(204))
    assert delete_cheatsheet("cs_1") is None
