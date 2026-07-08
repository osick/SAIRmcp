from __future__ import annotations

from typing import Any

from ..app import get_client, mcp


@mcp.tool()
def list_competitions(cursor: str | None = None, limit: int | None = None) -> dict:
    """List competitions visible through the public API.

    Scope: competition.read. Cursor-paginated (default limit 25, max 100):
    pass the previous response's nextCursor to fetch the next page; a
    nextCursor of null means there are no more pages.
    """
    return get_client().get("/competitions", params={"cursor": cursor, "limit": limit})


@mcp.tool()
def get_competition(competition_id: str) -> dict:
    """Get one competition's detail, including its submissionSpec.

    Scope: competition.read. submissionSpec (schema, metaSchema, permission,
    window, limits, catalog) is the only source of truth for how to build a
    submission payload for this competition -- read it before calling
    submit_competition_entry or submit_playground_run.
    """
    return get_client().get(f"/competitions/{competition_id}")


@mcp.tool()
def get_my_participation(competition_id: str) -> dict:
    """Get the caller's participation status in one competition.

    Scope: competition.read. Returns canSubmit and, when false,
    submitBlockedReason (EMAIL_NOT_VERIFIED, NOT_ENROLLED, NOT_TEAM_OWNER,
    BEFORE_WINDOW, AFTER_WINDOW). Treat this as the source of truth for
    whether a submission should be attempted right now.
    """
    return get_client().get(f"/competitions/{competition_id}/me")


@mcp.tool()
def get_leaderboard(competition_id: str, cursor: str | None = None, limit: int | None = None) -> dict:
    """List published leaderboard rows for a competition.

    Scope: competition.read. Cursor-paginated. Always returns 200; use
    data.meta.published (not the emptiness of items) to tell whether the
    leaderboard has been published yet.
    """
    return get_client().get(
        f"/competitions/{competition_id}/leaderboard", params={"cursor": cursor, "limit": limit}
    )


@mcp.tool()
def get_my_leaderboard_standing(competition_id: str) -> dict:
    """Get the caller's own leaderboard entry for a competition.

    Scope: competition.read. Returns {"entry": null} when the caller isn't
    ranked yet (no team, no scoring placements, or leaderboard unpublished).
    """
    return get_client().get(f"/competitions/{competition_id}/leaderboard/me")


@mcp.tool()
def submit_competition_entry(
    competition_id: str, payload: dict[str, Any], meta: dict[str, Any] | None = None
) -> dict:
    """Create or replace the caller's submission for a competition.

    Scope: competition.write. `payload`'s shape is selected by the
    competition's submissionSpec.kind -- call get_competition first and
    build payload from submissionSpec.schema. Known kinds today:

    - cheatsheet: {"content": "<text>"}
    - model-reference: {"modelName": "<owner>/<name>", "commitHash": "<40-hex-char sha>"}
    - solver-participation: {"track": "<id>", "modelId": "<id>", "solverCode": "<lean 4 source>"}
    - igp24-polynomial: {"polynomials": ["<25 comma-separated coefficients a_0..a_24>", ...]}

    `meta` is optional (e.g. {"description": "...", "contributorNetworkItemId": "..."}),
    validated against submissionSpec.metaSchema. For igp24-polynomial every
    call creates a brand-new submission; other kinds overwrite the existing
    entry for that competition (or track) in place and keep the same
    submissionId.
    """
    body: dict[str, Any] = {"payload": payload}
    if meta is not None:
        body["meta"] = meta
    return get_client().post(f"/competitions/{competition_id}/submissions", json=body)


@mcp.tool()
def get_my_submission(
    competition_id: str,
    track: str | None = None,
    cursor: str | None = None,
    limit: int | None = None,
) -> dict:
    """Get the caller's current submission for a competition.

    Scope: competition.read. For cheatsheet / model-reference /
    solver-participation this returns a single submission record (404 if
    none exists yet); pass `track` for track-based competitions. For
    igp24-polynomial this instead returns a cursor-paginated list of every
    past submission (newest first) -- `cursor`/`limit` apply only to that
    kind and are ignored for the others.
    """
    return get_client().get(
        f"/competitions/{competition_id}/submissions/me",
        params={"track": track, "cursor": cursor, "limit": limit},
    )


@mcp.tool()
def get_submission_by_id(competition_id: str, submission_id: str) -> dict:
    """Get one submission by ID.

    Scope: competition.read. The caller can only read submissions they are
    allowed to access for this competition.
    """
    return get_client().get(f"/competitions/{competition_id}/submissions/{submission_id}")


@mcp.tool()
def download_submission_text(competition_id: str, submission_id: str) -> str:
    """Download the stored text body of a submission as plain text.

    Scope: competition.read. Returns payload.content (cheatsheet),
    payload.solverCode (solver-participation), or newline-joined
    payload.polynomials (igp24-polynomial). Raises NO_DOWNLOAD_FOR_KIND for
    model-reference submissions, which have no text body.
    """
    return get_client().request_text(
        "GET", f"/competitions/{competition_id}/submissions/{submission_id}/download"
    )


@mcp.tool()
def get_igp24_label_progress(
    cursor: str | None = None,
    limit: int | None = None,
    label: list[str] | None = None,
    labels: str | None = None,
    include_empty: bool | None = None,
) -> dict:
    """Get aggregate IGP24 participant progress by transitive group label.

    Scope: competition.read. Bulk aggregate endpoint over the ~25,000-label
    IGP24 universe; returns data.labels[] rather than data.items[]. Before
    publication returns labels: [], meta.published: false. `limit` defaults
    to 100 and maxes at 5000 (higher than the default list-endpoint max) so
    a full sweep takes about 5 requests. `label` is a repeatable filter list
    (e.g. ["24T1", "24T3"]); `labels` is the same filter as one
    comma-separated string -- use one or the other. Changing filters
    invalidates a previous cursor.
    """
    params: dict[str, Any] = {
        "cursor": cursor,
        "limit": limit,
        "labels": labels,
        "includeEmpty": include_empty,
    }
    if label:
        params["label"] = label
    return get_client().get("/competitions/igp24/labels/progress", params=params)
