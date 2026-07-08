import httpx
import respx

from sair_mcp.tools.playground import (
    cancel_playground_run,
    get_playground_problem_set,
    get_playground_run,
    get_playground_usage,
    list_playground_models,
    list_playground_problem_sets,
    list_playground_run_results,
    list_playground_runs,
    stream_playground_run_events,
    submit_playground_run,
)

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_list_playground_models(sair_client):
    respx.get(f"{BASE_URL}/competitions/modular-arithmetic-challenge/playground/models").mock(
        return_value=httpx.Response(
            200,
            json={
                "ok": True,
                "data": {"items": [{"id": "m1", "name": "Model 1"}], "nextCursor": None, "meta": {"creditRate": 0.001}},
            },
        )
    )
    result = list_playground_models("modular-arithmetic-challenge")
    assert result["items"][0]["id"] == "m1"


@respx.mock
def test_list_playground_problem_sets(sair_client):
    respx.get(f"{BASE_URL}/competitions/modular-arithmetic-challenge/playground/problem-sets").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    result = list_playground_problem_sets("modular-arithmetic-challenge")
    assert result == {"items": [], "nextCursor": None}


@respx.mock
def test_get_playground_problem_set(sair_client):
    respx.get(f"{BASE_URL}/competitions/modular-arithmetic-challenge/playground/problem-sets/mps_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "mps_1", "title": "T", "items": []}})
    )
    result = get_playground_problem_set("modular-arithmetic-challenge", "mps_1")
    assert result["id"] == "mps_1"


@respx.mock
def test_submit_playground_run_sends_request_body_as_is(sair_client):
    route = respx.post(f"{BASE_URL}/competitions/modular-arithmetic-challenge/playground/runs").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"runId": "run_1", "status": "pending"}})
    )
    run_request = {"modelName": "a/b", "commitHash": "0" * 40, "problemSetId": "mps_1"}
    result = submit_playground_run("modular-arithmetic-challenge", run_request)
    assert result == {"runId": "run_1", "status": "pending"}
    import json as _json

    assert _json.loads(route.calls.last.request.content) == run_request


@respx.mock
def test_list_playground_runs_passes_filters(sair_client):
    route = respx.get(f"{BASE_URL}/competitions/igp24/playground/runs").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    list_playground_runs("igp24", status="done", model_id="m1", problem_set="ps1")
    params = route.calls.last.request.url.params
    assert params["status"] == "done"
    assert params["modelId"] == "m1"
    assert params["problemSet"] == "ps1"


@respx.mock
def test_get_playground_run(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/playground/runs/run_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"runId": "run_1", "status": "done"}})
    )
    result = get_playground_run("igp24", "run_1")
    assert result["status"] == "done"


@respx.mock
def test_cancel_playground_run(sair_client):
    respx.post(f"{BASE_URL}/competitions/igp24/playground/runs/run_1/cancel").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"runId": "run_1", "status": "cancelled"}})
    )
    result = cancel_playground_run("igp24", "run_1")
    assert result["status"] == "cancelled"


@respx.mock
def test_list_playground_run_results(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/playground/runs/run_1/results").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    result = list_playground_run_results("igp24", "run_1")
    assert result == {"items": [], "nextCursor": None}


@respx.mock
def test_get_playground_usage(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/playground/usage").mock(
        return_value=httpx.Response(
            200,
            json={
                "ok": True,
                "data": {
                    "credits": {"balance": 10, "currency": "credit", "rate": 0.001},
                    "runs": {"total": 1, "last30Days": 1},
                    "updatedAt": "2026-05-20T02:14:00Z",
                },
            },
        )
    )
    result = get_playground_usage("igp24")
    assert result["credits"]["balance"] == 10


@respx.mock
def test_stream_playground_run_events_collects_verdicts_until_stream_closes(sair_client):
    body = 'data: {"problemId":"p1","verdict":"proved","elapsedMs":10,"errorSnippet":null}\n\n'
    respx.get(f"{BASE_URL}/competitions/x/playground/runs/run_1/events").mock(
        return_value=httpx.Response(200, content=body)
    )
    result = stream_playground_run_events("x", "run_1")
    assert result["ended_reason"] == "completed"
    assert result["verdicts"] == [{"problemId": "p1", "verdict": "proved", "elapsedMs": 10, "errorSnippet": None}]


@respx.mock
def test_stream_playground_run_events_reports_timeout(sair_client):
    respx.get(f"{BASE_URL}/competitions/x/playground/runs/run_1/events").mock(
        side_effect=httpx.ReadTimeout("timed out")
    )
    result = stream_playground_run_events("x", "run_1", timeout_seconds=1)
    assert result == {"verdicts": [], "ended_reason": "timeout"}


def test_stream_playground_run_events_clamps_timeout_to_300(sair_client, monkeypatch):
    captured = {}

    def fake_stream_sse(path, timeout=30):
        captured["timeout"] = timeout
        return iter([])

    monkeypatch.setattr(sair_client, "stream_sse", fake_stream_sse)
    stream_playground_run_events("x", "run_1", timeout_seconds=10_000)
    assert captured["timeout"] == 300
