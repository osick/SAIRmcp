import httpx
import pytest
import respx

from sair_mcp.client import SairApiError, SairClient

BASE_URL = "https://sair.test/api/public/v1"


@pytest.fixture
def client():
    c = SairClient(api_key="test_key", base_url=BASE_URL)
    yield c
    c.close()


@respx.mock
def test_get_unwraps_ok_envelope(client):
    respx.get(f"{BASE_URL}/me").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"key": {"id": "key_1"}}})
    )
    result = client.get("/me")
    assert result == {"key": {"id": "key_1"}}


@respx.mock
def test_get_sends_bearer_auth_header(client):
    route = respx.get(f"{BASE_URL}/me").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {}})
    )
    client.get("/me")
    assert route.calls.last.request.headers["Authorization"] == "Bearer test_key"


@respx.mock
def test_get_drops_none_params(client):
    route = respx.get(f"{BASE_URL}/competitions").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    client.get("/competitions", params={"cursor": None, "limit": 10})
    assert route.calls.last.request.url.params == httpx.QueryParams({"limit": "10"})


@respx.mock
def test_error_envelope_raises_sair_api_error(client):
    respx.get(f"{BASE_URL}/me").mock(
        return_value=httpx.Response(
            401,
            json={"ok": False, "error": {"code": "INVALID_API_KEY", "message": "bad key", "details": {}}},
        )
    )
    with pytest.raises(SairApiError) as exc_info:
        client.get("/me")
    err = exc_info.value
    assert err.code == "INVALID_API_KEY"
    assert err.message == "bad key"
    assert err.status == 401
    assert err.retry_after is None


@respx.mock
def test_429_parses_retry_after_header(client):
    respx.get(f"{BASE_URL}/competitions").mock(
        return_value=httpx.Response(
            429,
            headers={"Retry-After": "17"},
            json={"ok": False, "error": {"code": "ACCOUNT_RATE_LIMIT_EXCEEDED", "message": "slow down", "details": {}}},
        )
    )
    with pytest.raises(SairApiError) as exc_info:
        client.get("/competitions")
    assert exc_info.value.retry_after == 17


@respx.mock
def test_delete_returns_none_on_204(client):
    respx.delete(f"{BASE_URL}/cheatsheets/cs_1").mock(return_value=httpx.Response(204))
    assert client.delete("/cheatsheets/cs_1") is None


@respx.mock
def test_request_text_returns_plain_body(client):
    respx.get(f"{BASE_URL}/competitions/igp24/submissions/sub_1/download").mock(
        return_value=httpx.Response(200, text="1,1,0,1\n", headers={"Content-Type": "text/plain"})
    )
    body = client.request_text("GET", "/competitions/igp24/submissions/sub_1/download")
    assert body == "1,1,0,1\n"


@respx.mock
def test_request_text_raises_on_error(client):
    respx.get(f"{BASE_URL}/competitions/modular-arithmetic-challenge/submissions/sub_1/download").mock(
        return_value=httpx.Response(
            404,
            json={"ok": False, "error": {"code": "NO_DOWNLOAD_FOR_KIND", "message": "no body", "details": {}}},
        )
    )
    with pytest.raises(SairApiError, match="NO_DOWNLOAD_FOR_KIND"):
        client.request_text(
            "GET", "/competitions/modular-arithmetic-challenge/submissions/sub_1/download"
        )


@respx.mock
def test_stream_sse_yields_data_lines(client):
    body = 'data: {"problemId":"p1","verdict":"proved"}\n\ndata: {"problemId":"p2","verdict":"failed"}\n\n'
    respx.get(f"{BASE_URL}/competitions/x/playground/runs/run_1/events").mock(
        return_value=httpx.Response(200, content=body, headers={"Content-Type": "text/event-stream"})
    )
    events = list(client.stream_sse("/competitions/x/playground/runs/run_1/events"))
    assert events == ['{"problemId":"p1","verdict":"proved"}', '{"problemId":"p2","verdict":"failed"}']


@respx.mock
def test_stream_sse_raises_on_error_status(client):
    respx.get(f"{BASE_URL}/competitions/x/playground/runs/run_1/events").mock(
        return_value=httpx.Response(
            404, json={"ok": False, "error": {"code": "NOT_FOUND", "message": "no run", "details": {}}}
        )
    )
    with pytest.raises(SairApiError, match="NOT_FOUND"):
        list(client.stream_sse("/competitions/x/playground/runs/run_1/events"))
