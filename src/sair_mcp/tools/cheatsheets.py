from __future__ import annotations

from typing import Any

from ..app import get_client, mcp


@mcp.tool()
def list_cheatsheets(cursor: str | None = None, limit: int | None = None) -> dict:
    """List cheatsheets owned by the calling account (content omitted).

    Scope: playground.read.
    """
    return get_client().get("/cheatsheets", params={"cursor": cursor, "limit": limit})


@mcp.tool()
def get_cheatsheet(cheatsheet_id: str) -> dict:
    """Get one cheatsheet, including its content body.

    Scope: playground.read.
    """
    return get_client().get(f"/cheatsheets/{cheatsheet_id}")


@mcp.tool()
def create_cheatsheet(
    title: str, content: str, source_contributor_network_item_id: str | None = None
) -> dict:
    """Create a cheatsheet owned by the calling account.

    Scope: playground.write. Can be referenced from a Playground run
    (configurations[].cheatsheet) and submitted to a cheatsheet-kind
    competition.
    """
    body: dict[str, Any] = {"title": title, "content": content}
    if source_contributor_network_item_id is not None:
        body["sourceContributorNetworkItemId"] = source_contributor_network_item_id
    return get_client().post("/cheatsheets", json=body)


@mcp.tool()
def update_cheatsheet(cheatsheet_id: str, title: str | None = None, content: str | None = None) -> dict:
    """Partially update a cheatsheet. Provide at least one field.

    Scope: playground.write. Raises CHEATSHEET_LOCKED (403) if the
    cheatsheet is currently published on the Contributor Network -- withdraw
    it first.
    """
    body: dict[str, Any] = {}
    if title is not None:
        body["title"] = title
    if content is not None:
        body["content"] = content
    return get_client().patch(f"/cheatsheets/{cheatsheet_id}", json=body)


@mcp.tool()
def delete_cheatsheet(cheatsheet_id: str) -> None:
    """Delete a cheatsheet owned by the calling account.

    Scope: playground.write. Raises CHEATSHEET_LOCKED (403) if published on
    the Contributor Network -- withdraw it first.
    """
    return get_client().delete(f"/cheatsheets/{cheatsheet_id}")
