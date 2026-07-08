from __future__ import annotations

from typing import Any

from ..app import get_client, mcp


@mcp.tool()
def list_solver_templates(
    track: str | None = None, cursor: str | None = None, limit: int | None = None
) -> dict:
    """List solver templates owned by the calling account (solverCode omitted).

    Scope: playground.read. `track` filters by track ID, e.g. "solo" or "marathon".
    """
    return get_client().get("/solver-templates", params={"track": track, "cursor": cursor, "limit": limit})


@mcp.tool()
def get_solver_template(template_id: str) -> dict:
    """Get one solver template, including its Lean 4 solverCode.

    Scope: playground.read.
    """
    return get_client().get(f"/solver-templates/{template_id}")


@mcp.tool()
def create_solver_template(
    title: str,
    solver_code: str,
    track: str | None = None,
    source_contributor_network_item_id: str | None = None,
) -> dict:
    """Create a solver template owned by the calling account.

    Scope: playground.write. `track` defaults to "solo" server-side if
    omitted. Can be copied into a Playground run and submitted to a
    solver-participation competition.
    """
    body: dict[str, Any] = {"title": title, "solverCode": solver_code}
    if track is not None:
        body["track"] = track
    if source_contributor_network_item_id is not None:
        body["sourceContributorNetworkItemId"] = source_contributor_network_item_id
    return get_client().post("/solver-templates", json=body)


@mcp.tool()
def update_solver_template(
    template_id: str, title: str | None = None, solver_code: str | None = None
) -> dict:
    """Partially update a solver template. Provide at least one field.

    Scope: playground.write. `track` and its source item are fixed after
    creation. Raises SOLVER_TEMPLATE_LOCKED (403) if published on the
    Contributor Network -- withdraw it first.
    """
    body: dict[str, Any] = {}
    if title is not None:
        body["title"] = title
    if solver_code is not None:
        body["solverCode"] = solver_code
    return get_client().patch(f"/solver-templates/{template_id}", json=body)


@mcp.tool()
def delete_solver_template(template_id: str) -> None:
    """Delete a solver template owned by the calling account.

    Scope: playground.write. Raises SOLVER_TEMPLATE_LOCKED (403) if
    published on the Contributor Network -- withdraw it first.
    """
    return get_client().delete(f"/solver-templates/{template_id}")
