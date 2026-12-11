"""Optional web search through the Exa MCP server.

If EXA_API_KEY is not set, `exa_search_mcp` is None and agents simply run
without web search.
"""

from agents.mcp import MCPServerStreamableHttp

from coach.config import EXA_API_KEY

exa_search_mcp = None
if EXA_API_KEY:
    # Exa can be slow under load, so allow up to 90 seconds.
    exa_search_mcp = MCPServerStreamableHttp(
        name="Exa Search MCP",
        params={
            "url": f"https://mcp.exa.ai/mcp?exaApiKey={EXA_API_KEY}",
            "timeout": 90,
        },
        client_session_timeout_seconds=90,
        cache_tools_list=True,
        max_retry_attempts=1,
    )

_connected = False


def mcp_servers() -> list:
    """List of MCP servers to attach to an agent (empty when Exa is disabled)."""
    return [exa_search_mcp] if exa_search_mcp else []


async def connect_mcp() -> None:
    """Connect once per process; safe to call on every chat start."""
    global _connected
    if exa_search_mcp and not _connected:
        await exa_search_mcp.connect()
        _connected = True
