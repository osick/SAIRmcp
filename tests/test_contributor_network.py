import httpx
import respx

from sair_mcp.tools.contributor_network import (
    create_contributor_network_comment,
    delete_contributor_network_comment,
    favorite_contributor_network_item,
    get_contributor_network_global_graph,
    get_contributor_network_item,
    get_contributor_network_item_benchmark,
    get_contributor_network_item_graph,
    list_contributor_network_benchmarks,
    list_contributor_network_comments,
    list_contributor_network_items,
    publish_contributor_network_item,
    unfavorite_contributor_network_item,
    withdraw_contributor_network_item,
)

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_list_contributor_network_items_passes_camelcase_filters(sair_client):
    route = respx.get(f"{BASE_URL}/contributor-network/items").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    list_contributor_network_items(competition_id="igp24", kind="model-reference", public_code="MAC01-000042")
    params = route.calls.last.request.url.params
    assert params["competitionId"] == "igp24"
    assert params["kind"] == "model-reference"
    assert params["publicCode"] == "MAC01-000042"


@respx.mock
def test_get_contributor_network_item(sair_client):
    respx.get(f"{BASE_URL}/contributor-network/items/cn_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cn_1", "content": "body"}})
    )
    result = get_contributor_network_item("cn_1")
    assert result["content"] == "body"


@respx.mock
def test_publish_contributor_network_item_builds_camelcase_body(sair_client):
    route = respx.post(f"{BASE_URL}/contributor-network/items").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cn_1"}})
    )
    publish_contributor_network_item(
        competition_id="modular-arithmetic-challenge",
        kind="model-reference",
        source={"from": "model-reference", "modelName": "a/b", "commitHash": "0" * 40},
        remark="note",
    )
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body == {
        "competitionId": "modular-arithmetic-challenge",
        "kind": "model-reference",
        "source": {"from": "model-reference", "modelName": "a/b", "commitHash": "0" * 40},
        "remark": "note",
    }


@respx.mock
def test_publish_contributor_network_item_solver_template_fields(sair_client):
    route = respx.post(f"{BASE_URL}/contributor-network/items").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cn_2"}})
    )
    publish_contributor_network_item(
        competition_id="mathematics-distillation-challenge-equational-theories-stage2",
        kind="solver-template",
        source={"from": "solver-template", "solverTemplateId": "sst_1"},
        parent_contributor_network_item_id="cn_1",
        track="solo",
        model_id="openai-gpt-oss-120b",
    )
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body["parentContributorNetworkItemId"] == "cn_1"
    assert body["track"] == "solo"
    assert body["modelId"] == "openai-gpt-oss-120b"


@respx.mock
def test_withdraw_contributor_network_item(sair_client):
    respx.delete(f"{BASE_URL}/contributor-network/items/cn_1").mock(return_value=httpx.Response(204))
    assert withdraw_contributor_network_item("cn_1") is None


@respx.mock
def test_favorite_contributor_network_item(sair_client):
    respx.put(f"{BASE_URL}/contributor-network/items/cn_1/favorite").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"favorited": True, "favoriteCount": 5}})
    )
    result = favorite_contributor_network_item("cn_1")
    assert result["favoriteCount"] == 5


@respx.mock
def test_unfavorite_contributor_network_item(sair_client):
    respx.delete(f"{BASE_URL}/contributor-network/items/cn_1/favorite").mock(return_value=httpx.Response(204))
    assert unfavorite_contributor_network_item("cn_1") is None


@respx.mock
def test_list_contributor_network_comments(sair_client):
    respx.get(f"{BASE_URL}/contributor-network/items/cn_1/comments").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    assert list_contributor_network_comments("cn_1") == {"items": [], "nextCursor": None}


@respx.mock
def test_create_contributor_network_comment(sair_client):
    route = respx.post(f"{BASE_URL}/contributor-network/items/cn_1/comments").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "cmt_1", "body": "hi"}})
    )
    result = create_contributor_network_comment("cn_1", body="hi")
    assert result["id"] == "cmt_1"
    import json as _json

    assert _json.loads(route.calls.last.request.content) == {"body": "hi"}


@respx.mock
def test_delete_contributor_network_comment(sair_client):
    respx.delete(f"{BASE_URL}/contributor-network/items/cn_1/comments/cmt_1").mock(
        return_value=httpx.Response(204)
    )
    assert delete_contributor_network_comment("cn_1", "cmt_1") is None


@respx.mock
def test_get_contributor_network_item_graph(sair_client):
    respx.get(f"{BASE_URL}/contributor-network/items/cn_1/graph").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"nodes": [], "edges": []}})
    )
    assert get_contributor_network_item_graph("cn_1") == {"nodes": [], "edges": []}


@respx.mock
def test_get_contributor_network_global_graph_passes_filters(sair_client):
    route = respx.get(f"{BASE_URL}/contributor-network/graph").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"nodes": [], "edges": []}})
    )
    get_contributor_network_global_graph(competition_id="igp24", kind="model-reference")
    params = route.calls.last.request.url.params
    assert params["competitionId"] == "igp24"
    assert params["kind"] == "model-reference"


@respx.mock
def test_list_contributor_network_benchmarks_camelcase_filters(sair_client):
    route = respx.get(f"{BASE_URL}/contributor-network/benchmarks").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    list_contributor_network_benchmarks(
        competition_id="igp24", min_avg_accuracy=0.5, sort_by="publishedAt", sort_direction="asc"
    )
    params = route.calls.last.request.url.params
    assert params["competitionId"] == "igp24"
    assert params["minAvgAccuracy"] == "0.5"
    assert params["sortBy"] == "publishedAt"
    assert params["sortDirection"] == "asc"


@respx.mock
def test_get_contributor_network_item_benchmark(sair_client):
    respx.get(f"{BASE_URL}/contributor-network/items/cn_1/benchmark").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"itemId": "cn_1", "status": "done", "perModel": []}})
    )
    result = get_contributor_network_item_benchmark("cn_1")
    assert result["status"] == "done"
