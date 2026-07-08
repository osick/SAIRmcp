from __future__ import annotations

from typing import Any

from ..app import get_client, mcp


@mcp.tool()
def list_contributor_network_items(
    competition_id: str | None = None,
    kind: str | None = None,
    track: str | None = None,
    search: str | None = None,
    public_code: str | None = None,
    sort: str | None = None,
    cursor: str | None = None,
    limit: int | None = None,
) -> dict:
    """List visible Contributor Network items (content/solverCode/model fields omitted).

    Scope: contributor-network.read. `kind` is one of cheatsheet /
    solver-template / model-reference. `track` applies when
    kind=solver-template. `public_code` does an exact lookup by shareable
    code (e.g. "MAC01-000042") and ignores `cursor` when given. `sort` is
    "newest" (default) or "earliest".
    """
    return get_client().get(
        "/contributor-network/items",
        params={
            "competitionId": competition_id,
            "kind": kind,
            "track": track,
            "search": search,
            "publicCode": public_code,
            "sort": sort,
            "cursor": cursor,
            "limit": limit,
        },
    )


@mcp.tool()
def get_contributor_network_item(item_id: str) -> dict:
    """Get one Contributor Network item with its full payload.

    Scope: contributor-network.read. Includes `content` (cheatsheet),
    `solverCode` (solver-template), or `modelName`/`commitHash`
    (model-reference), plus `parent` lineage.
    """
    return get_client().get(f"/contributor-network/items/{item_id}")


@mcp.tool()
def publish_contributor_network_item(
    competition_id: str,
    kind: str,
    source: dict[str, Any],
    parent_contributor_network_item_id: str | None = None,
    remark: str | None = None,
    track: str | None = None,
    model_id: str | None = None,
) -> dict:
    """Publish a saved resource, a submitted text body, inline text, or a model reference.

    Scope: contributor-network.write. `kind` must match `source["from"]`:
    "cheatsheet" (needs source.cheatsheetId), "solver-template" (needs
    source.solverTemplateId), "submission" (needs source.submissionId --
    only for cheatsheet/solver-participation submissions), "inline" (needs
    source.title plus source.content or source.solverCode), or
    "model-reference" (needs source.modelName and source.commitHash).
    `track`/`model_id` are required when kind=solver-template and must be
    omitted when kind=model-reference.
    """
    body: dict[str, Any] = {"competitionId": competition_id, "kind": kind, "source": source}
    if parent_contributor_network_item_id is not None:
        body["parentContributorNetworkItemId"] = parent_contributor_network_item_id
    if remark is not None:
        body["remark"] = remark
    if track is not None:
        body["track"] = track
    if model_id is not None:
        body["modelId"] = model_id
    return get_client().post("/contributor-network/items", json=body)


@mcp.tool()
def withdraw_contributor_network_item(item_id: str) -> None:
    """Withdraw (unpublish) an item authored by the calling account.

    Scope: contributor-network.write. Withdrawn items disappear from
    listings, direct lookups, graphs, and benchmark results.
    """
    return get_client().delete(f"/contributor-network/items/{item_id}")


@mcp.tool()
def favorite_contributor_network_item(item_id: str) -> dict:
    """Set the caller's favorite flag for an item (idempotent).

    Scope: contributor-network.write.
    """
    return get_client().put(f"/contributor-network/items/{item_id}/favorite")


@mcp.tool()
def unfavorite_contributor_network_item(item_id: str) -> None:
    """Clear the caller's favorite flag for an item (idempotent).

    Scope: contributor-network.write. Refetch the item to read the updated
    favoriteCount.
    """
    return get_client().delete(f"/contributor-network/items/{item_id}/favorite")


@mcp.tool()
def list_contributor_network_comments(item_id: str, cursor: str | None = None, limit: int | None = None) -> dict:
    """List comments on an item, oldest first.

    Scope: contributor-network.read. Soft-deleted comments remain for
    thread continuity with body/author.displayName set to null.
    """
    return get_client().get(
        f"/contributor-network/items/{item_id}/comments", params={"cursor": cursor, "limit": limit}
    )


@mcp.tool()
def create_contributor_network_comment(item_id: str, body: str) -> dict:
    """Create a comment on an item.

    Scope: contributor-network.write. `body` must be non-empty after trim
    and at most 5000 characters.
    """
    return get_client().post(f"/contributor-network/items/{item_id}/comments", json={"body": body})


@mcp.tool()
def delete_contributor_network_comment(item_id: str, comment_id: str) -> None:
    """Soft-delete a comment.

    Scope: contributor-network.write. Callers may delete their own
    comments; item authors may delete any comment on their own items.
    """
    return get_client().delete(f"/contributor-network/items/{item_id}/comments/{comment_id}")


@mcp.tool()
def get_contributor_network_item_graph(item_id: str) -> dict:
    """Get the lineage subgraph rooted at one item (ancestors + descendants).

    Scope: contributor-network.read. `depth` in the response is relative to
    the anchor item: negative for ancestors, 0 for the anchor itself.
    """
    return get_client().get(f"/contributor-network/items/{item_id}/graph")


@mcp.tool()
def get_contributor_network_global_graph(competition_id: str | None = None, kind: str | None = None) -> dict:
    """Get the lineage graph across all visible items.

    Scope: contributor-network.read. Capped at 2000 nodes -- add
    `competition_id`/`kind` filters if you hit GRAPH_TOO_LARGE (413).
    """
    return get_client().get(
        "/contributor-network/graph", params={"competitionId": competition_id, "kind": kind}
    )


@mcp.tool()
def list_contributor_network_benchmarks(
    competition_id: str | None = None,
    problem_set: str | None = None,
    model_id: str | None = None,
    min_avg_accuracy: float | None = None,
    search: str | None = None,
    sort_by: str | None = None,
    sort_direction: str | None = None,
    cursor: str | None = None,
    limit: int | None = None,
) -> dict:
    """List platform-run benchmark summaries for published items.

    Scope: contributor-network.read. Benchmarks are platform-scheduled, not
    user-triggered. `sort_by` is "avgAccuracy" (default), "publishedAt", or
    "scoredTotal"; `sort_direction` is "desc" (default) or "asc".
    """
    return get_client().get(
        "/contributor-network/benchmarks",
        params={
            "competitionId": competition_id,
            "problemSet": problem_set,
            "modelId": model_id,
            "minAvgAccuracy": min_avg_accuracy,
            "search": search,
            "sortBy": sort_by,
            "sortDirection": sort_direction,
            "cursor": cursor,
            "limit": limit,
        },
    )


@mcp.tool()
def get_contributor_network_item_benchmark(item_id: str) -> dict:
    """Get the per-model benchmark breakdown for one item.

    Scope: contributor-network.read.
    """
    return get_client().get(f"/contributor-network/items/{item_id}/benchmark")
