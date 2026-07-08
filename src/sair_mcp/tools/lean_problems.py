from __future__ import annotations

from typing import Any

from ..app import get_client, mcp


@mcp.tool()
def list_custom_problems(cursor: str | None = None, limit: int | None = None) -> dict:
    """List private Lean statement pairs (custom problems) owned by the calling account.

    Scope: playground.read.
    """
    return get_client().get("/lean-problems", params={"cursor": cursor, "limit": limit})


@mcp.tool()
def get_custom_problem(problem_id: str) -> dict:
    """Get one custom Lean problem owned by the calling account.

    Scope: playground.read.
    """
    return get_client().get(f"/lean-problems/{problem_id}")


@mcp.tool()
def create_custom_problem(
    lhs_text: str, rhs_text: str, lhs_name: str | None = None, rhs_name: str | None = None
) -> dict:
    """Create an immutable private Lean statement pair.

    Scope: playground.write. `lhs_name`/`rhs_name` are derived automatically
    if omitted. Use the returned `id` in `problemIds` for a
    solver-participation Playground run.
    """
    body: dict[str, Any] = {"lhsText": lhs_text, "rhsText": rhs_text}
    if lhs_name is not None:
        body["lhsName"] = lhs_name
    if rhs_name is not None:
        body["rhsName"] = rhs_name
    return get_client().post("/lean-problems", json=body)


@mcp.tool()
def delete_custom_problem(problem_id: str) -> None:
    """Delete a custom Lean problem owned by the calling account.

    Scope: playground.write. Existing runs that referenced the problem keep
    their own stored copy and history.
    """
    return get_client().delete(f"/lean-problems/{problem_id}")
