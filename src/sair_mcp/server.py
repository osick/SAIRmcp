from __future__ import annotations

from .app import mcp
from .tools import (  # noqa: F401  (imported for tool-registration side effects)
    account,
    cheatsheets,
    competitions,
    contributor_network,
    lean_problems,
    playground,
    solver_templates,
)


def main() -> None:
    """Entry point: run the MCP server over stdio."""
    mcp.run()
