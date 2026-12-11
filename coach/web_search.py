"""Optional web search through the Exa MCP server.

If EXA_API_KEY is not set, `exa_search_mcp` is None and agents simply run
without web search.
"""

import copy

from agents.mcp import MCPServerStreamableHttp

from coach.config import EXA_API_KEY, LLM_PROVIDER

# JSON-schema keywords that Gemini (and some other OpenAI-compatible
# providers) reject with "400 Bad Request". OpenAI ignores them.
_GEMINI_UNSUPPORTED_KEYS = {"$schema", "$id", "$comment", "additionalProperties"}


def _clean_schema(node):
    if isinstance(node, dict):
        return {
            k: _clean_schema(v)
            for k, v in node.items()
            if k not in _GEMINI_UNSUPPORTED_KEYS
        }
    if isinstance(node, list):
        return [_clean_schema(v) for v in node]
    return node


class GeminiSafeMCPServer(MCPServerStreamableHttp):
    """Streamable-HTTP MCP server whose tool schemas Gemini accepts."""

    async def list_tools(self, *args, **kwargs):
        tools = await super().list_tools(*args, **kwargs)
        if LLM_PROVIDER == "openai":
            return tools
        cleaned = []
        for tool in tools:
            tool = copy.copy(tool)
            tool.inputSchema = _clean_schema(tool.inputSchema)
            cleaned.append(tool)
        return cleaned


exa_search_mcp = None
if EXA_API_KEY:
    # Exa can be slow under load, so allow up to 90 seconds.
    exa_search_mcp = GeminiSafeMCPServer(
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
