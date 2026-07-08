from __future__ import annotations

import json
from typing import Any

import httpx

from ..app import get_client, mcp

MAX_STREAM_TIMEOUT_SECONDS = 300


@mcp.tool()
def list_playground_models(competition_id: str, cursor: str | None = None, limit: int | None = None) -> dict:
    """List Playground model IDs accepted in a run for this competition.

    Scope: playground.read. Only call this when the competition's
    capabilities.playground is true. Model IDs are opaque tokens (some are
    OpenRouter-style `provider/name`, others are hyphenated) -- don't parse
    them, just pass the `id` field back in run requests.
    """
    return get_client().get(
        f"/competitions/{competition_id}/playground/models", params={"cursor": cursor, "limit": limit}
    )


@mcp.tool()
def list_playground_problem_sets(
    competition_id: str, cursor: str | None = None, limit: int | None = None
) -> dict:
    """List Playground problem sets available for practice runs.

    Scope: playground.read.
    """
    return get_client().get(
        f"/competitions/{competition_id}/playground/problem-sets", params={"cursor": cursor, "limit": limit}
    )


@mcp.tool()
def get_playground_problem_set(competition_id: str, problem_set_id: str) -> dict:
    """Get every problem in one Playground problem set (not paginated).

    Scope: playground.read. Row shape depends on competition kind:
    equation problems (index, equation1, equation2, goldAnswer) for
    cheatsheet competitions, Lean problems (id, lhsName, lhsText, rhsName,
    rhsText, isCustom) for solver-participation competitions.
    """
    return get_client().get(f"/competitions/{competition_id}/playground/problem-sets/{problem_set_id}")


@mcp.tool()
def submit_playground_run(competition_id: str, run_request: dict[str, Any]) -> dict:
    """Create a Playground practice run.

    Scope: playground.write. `run_request`'s shape depends on the
    competition's submissionSpec.kind -- read get_competition first. Known
    shapes today:

    - cheatsheet: {"models": ["<modelId>", ...], "problems": [{"problemSet": "<id>", "index": 0} | {"custom": {"equation1": "...", "equation2": "...", "goldAnswer": true}}, ...], "configurations": [{"cheatsheet": "<cheatsheetId>"}, ...] (optional, omit for an unconditioned baseline), "repeat": 1 (optional, max 5)}
    - solver-participation: {"solverCode": "<lean 4 source>", "solverName": "<label>" (optional), "problemIds": ["<id>", ...], "allowedModels": ["<modelId>", ...] (optional)}
    - model-reference: {"modelName": "<owner>/<name>", "commitHash": "<40-hex-char sha>", "problemSetId": "<id>", "hfToken": "<token>" (optional, for private/gated repos), "note": "<=500 chars" (optional)}

    Returns {"runId": ..., "status": "pending"}. Poll get_playground_run /
    list_playground_run_results for progress.
    """
    return get_client().post(f"/competitions/{competition_id}/playground/runs", json=run_request)


@mcp.tool()
def list_playground_runs(
    competition_id: str,
    status: str | None = None,
    model_id: str | None = None,
    problem_set: str | None = None,
    cursor: str | None = None,
    limit: int | None = None,
) -> dict:
    """List Playground runs created by the caller for this competition.

    Scope: playground.read. `status` is one of pending/running/done/failed/
    cancelled. `problem_set` applies to equation-style competitions only.
    """
    return get_client().get(
        f"/competitions/{competition_id}/playground/runs",
        params={
            "status": status,
            "modelId": model_id,
            "problemSet": problem_set,
            "cursor": cursor,
            "limit": limit,
        },
    )


@mcp.tool()
def get_playground_run(competition_id: str, run_id: str) -> dict:
    """Get one Playground run: params, summary, and timing.

    Scope: playground.read. Lean competitions also include verdicts[].
    """
    return get_client().get(f"/competitions/{competition_id}/playground/runs/{run_id}")


@mcp.tool()
def cancel_playground_run(competition_id: str, run_id: str) -> dict:
    """Cancel a pending or running Playground run.

    Scope: playground.write. Already-terminal runs raise RUN_NOT_CANCELLABLE
    (409).
    """
    return get_client().post(f"/competitions/{competition_id}/playground/runs/{run_id}/cancel")


@mcp.tool()
def list_playground_run_results(
    competition_id: str, run_id: str, cursor: str | None = None, limit: int | None = None
) -> dict:
    """List per-cell/per-problem result rows for a Playground run.

    Scope: playground.read. Row shape depends on competition kind
    (equation / Lean / model-reference result fields).
    """
    return get_client().get(
        f"/competitions/{competition_id}/playground/runs/{run_id}/results",
        params={"cursor": cursor, "limit": limit},
    )


@mcp.tool()
def stream_playground_run_events(
    competition_id: str, run_id: str, timeout_seconds: int = 120
) -> dict:
    """Collect Server-Sent Events for a solver-participation Playground run.

    Scope: playground.read. Only available for solver-participation
    competitions. This blocks for up to `timeout_seconds` (capped at 300)
    collecting one LeanVerdict per event as the run progresses, and returns
    once the run reaches a terminal status (stream closes) or the timeout
    elapses -- an MCP tool call is a single request/response, so this
    collects-then-returns rather than truly streaming incrementally.
    Returns {"verdicts": [...], "ended_reason": "completed" | "timeout"}.
    """
    timeout_seconds = min(timeout_seconds, MAX_STREAM_TIMEOUT_SECONDS)
    verdicts: list[dict[str, Any]] = []
    ended_reason = "completed"
    try:
        for line in get_client().stream_sse(
            f"/competitions/{competition_id}/playground/runs/{run_id}/events",
            timeout=timeout_seconds,
        ):
            verdicts.append(json.loads(line))
    except httpx.ReadTimeout:
        ended_reason = "timeout"
    return {"verdicts": verdicts, "ended_reason": ended_reason}


@mcp.tool()
def get_playground_usage(competition_id: str) -> dict:
    """Get the caller's accumulated Playground practice spend for this competition.

    Scope: playground.read. Returns credit balance, run counters, and
    either cellsExecuted (equation-style) or problemsAttempted (Lean /
    model-reference).
    """
    return get_client().get(f"/competitions/{competition_id}/playground/usage")
