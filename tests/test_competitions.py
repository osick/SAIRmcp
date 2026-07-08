import httpx
import respx

from sair_mcp.tools.competitions import (
    download_submission_text,
    get_competition,
    get_igp24_label_progress,
    get_leaderboard,
    get_my_leaderboard_standing,
    get_my_participation,
    get_my_submission,
    get_submission_by_id,
    list_competitions,
    submit_competition_entry,
)

BASE_URL = "https://sair.test/api/public/v1"


@respx.mock
def test_list_competitions_passes_cursor_and_limit(sair_client):
    route = respx.get(f"{BASE_URL}/competitions").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"items": [], "nextCursor": None}})
    )
    list_competitions(cursor="abc", limit=50)
    assert route.calls.last.request.url.params == httpx.QueryParams({"cursor": "abc", "limit": "50"})


@respx.mock
def test_get_competition_returns_detail(sair_client):
    respx.get(f"{BASE_URL}/competitions/modular-arithmetic-challenge").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"id": "modular-arithmetic-challenge"}})
    )
    result = get_competition("modular-arithmetic-challenge")
    assert result["id"] == "modular-arithmetic-challenge"


@respx.mock
def test_get_my_participation(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/me").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"canSubmit": True}})
    )
    result = get_my_participation("igp24")
    assert result["canSubmit"] is True


@respx.mock
def test_get_leaderboard(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/leaderboard").mock(
        return_value=httpx.Response(
            200, json={"ok": True, "data": {"items": [], "nextCursor": None, "meta": {"published": False, "publishedAt": None}}}
        )
    )
    result = get_leaderboard("igp24")
    assert result["meta"]["published"] is False


@respx.mock
def test_get_my_leaderboard_standing(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/leaderboard/me").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"entry": None}})
    )
    result = get_my_leaderboard_standing("igp24")
    assert result == {"entry": None}


@respx.mock
def test_submit_competition_entry_includes_meta_when_given(sair_client):
    route = respx.post(f"{BASE_URL}/competitions/modular-arithmetic-challenge/submissions").mock(
        return_value=httpx.Response(201, json={"ok": True, "data": {"submissionId": "sub_1"}})
    )
    result = submit_competition_entry(
        "modular-arithmetic-challenge",
        payload={"modelName": "a/b", "commitHash": "0" * 40},
        meta={"description": "v1"},
    )
    assert result == {"submissionId": "sub_1"}
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert body == {"payload": {"modelName": "a/b", "commitHash": "0" * 40}, "meta": {"description": "v1"}}


@respx.mock
def test_submit_competition_entry_omits_meta_when_not_given(sair_client):
    route = respx.post(f"{BASE_URL}/competitions/modular-arithmetic-challenge/submissions").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"submissionId": "sub_1"}})
    )
    submit_competition_entry("modular-arithmetic-challenge", payload={"modelName": "a/b", "commitHash": "0" * 40})
    import json as _json

    body = _json.loads(route.calls.last.request.content)
    assert "meta" not in body


@respx.mock
def test_get_my_submission_passes_track(sair_client):
    route = respx.get(
        f"{BASE_URL}/competitions/mathematics-distillation-challenge-equational-theories-stage2/submissions/me"
    ).mock(return_value=httpx.Response(200, json={"ok": True, "data": {"submissionId": "sub_1"}}))
    get_my_submission("mathematics-distillation-challenge-equational-theories-stage2", track="solo")
    assert route.calls.last.request.url.params == httpx.QueryParams({"track": "solo"})


@respx.mock
def test_get_submission_by_id(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/submissions/sub_1").mock(
        return_value=httpx.Response(200, json={"ok": True, "data": {"submissionId": "sub_1"}})
    )
    result = get_submission_by_id("igp24", "sub_1")
    assert result["submissionId"] == "sub_1"


@respx.mock
def test_download_submission_text(sair_client):
    respx.get(f"{BASE_URL}/competitions/igp24/submissions/sub_1/download").mock(
        return_value=httpx.Response(200, text="1,1,0,1\n")
    )
    assert download_submission_text("igp24", "sub_1") == "1,1,0,1\n"


@respx.mock
def test_get_igp24_label_progress_repeats_label_param(sair_client):
    route = respx.get(f"{BASE_URL}/competitions/igp24/labels/progress").mock(
        return_value=httpx.Response(
            200,
            json={
                "ok": True,
                "data": {"generatedAt": "x", "labels": [], "nextCursor": None, "meta": {"published": True, "publishedAt": None}},
            },
        )
    )
    get_igp24_label_progress(label=["24T1", "24T3"], include_empty=False)
    params = route.calls.last.request.url.params
    assert params.get_list("label") == ["24T1", "24T3"]
    assert params["includeEmpty"] == "false"
