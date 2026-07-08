import httpx
import respx

from sair_mcp.tools.lean_problems import (
    create_custom_problem,
    delete_custom_problem,
    get_custom_problem,
    list_custom_problems,
)

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_list_custom_problems(sair_client):
    respx.get(f"{BASE_URL}/lean-problems").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    assert list_custom_problems() == {"items": [], "nextCursor": None}


@respx.mock
def test_get_custom_problem(sair_client):
    respx.get(f"{BASE_URL}/lean-problems/prob_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "prob_1", "isCustom": True}})
    )
    result = get_custom_problem("prob_1")
    assert result["isCustom"] is True


@respx.mock
def test_create_custom_problem_sends_required_and_optional_fields(sair_client):
    route = respx.post(f"{BASE_URL}/lean-problems").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "prob_1"}})
    )
    create_custom_problem(lhs_text="lhs", rhs_text="rhs", lhs_name="my_lemma")
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body == {"lhsText": "lhs", "rhsText": "rhs", "lhsName": "my_lemma"}


@respx.mock
def test_create_custom_problem_sends_rhs_name_when_given(sair_client):
    route = respx.post(f"{BASE_URL}/lean-problems").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "prob_1"}})
    )
    create_custom_problem(lhs_text="lhs", rhs_text="rhs", rhs_name="my_lemma_alt")
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body == {"lhsText": "lhs", "rhsText": "rhs", "rhsName": "my_lemma_alt"}


@respx.mock
def test_delete_custom_problem(sair_client):
    respx.delete(f"{BASE_URL}/lean-problems/prob_1").mock(return_value=httpx.Response(204))
    assert delete_custom_problem("prob_1") is None
