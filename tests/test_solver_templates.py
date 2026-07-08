import httpx
import respx

from sair_mcp.tools.solver_templates import (
    create_solver_template,
    delete_solver_template,
    get_solver_template,
    list_solver_templates,
    update_solver_template,
)

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_list_solver_templates_passes_track_filter(sair_client):
    route = respx.get(f"{BASE_URL}/solver-templates").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    list_solver_templates(track="solo")
    assert route.calls.last.request.url.params["track"] == "solo"


@respx.mock
def test_get_solver_template(sair_client):
    respx.get(f"{BASE_URL}/solver-templates/sst_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "sst_1", "solverCode": "theorem ..."}})
    )
    result = get_solver_template("sst_1")
    assert result["solverCode"] == "theorem ..."


@respx.mock
def test_create_solver_template_default_body(sair_client):
    route = respx.post(f"{BASE_URL}/solver-templates").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "sst_1"}})
    )
    create_solver_template(title="T", solver_code="theorem t : True := by trivial")
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {
        "title": "T",
        "solverCode": "theorem t : True := by trivial",
    }


@respx.mock
def test_create_solver_template_with_track_and_source(sair_client):
    route = respx.post(f"{BASE_URL}/solver-templates").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "sst_1"}})
    )
    create_solver_template(
        title="T",
        solver_code="theorem t : True := by trivial",
        track="marathon",
        source_contributor_network_item_id="cn_1",
    )
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body["track"] == "marathon"
    assert body["sourceContributorNetworkItemId"] == "cn_1"


@respx.mock
def test_update_solver_template(sair_client):
    route = respx.patch(f"{BASE_URL}/solver-templates/sst_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "sst_1"}})
    )
    update_solver_template("sst_1", solver_code="theorem t2 : True := by trivial")
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {"solverCode": "theorem t2 : True := by trivial"}


@respx.mock
def test_update_solver_template_title_only(sair_client):
    route = respx.patch(f"{BASE_URL}/solver-templates/sst_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "sst_1"}})
    )
    update_solver_template("sst_1", title="New title")
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {"title": "New title"}


@respx.mock
def test_delete_solver_template(sair_client):
    respx.delete(f"{BASE_URL}/solver-templates/sst_1").mock(return_value=httpx.Response(204))
    assert delete_solver_template("sst_1") is None
