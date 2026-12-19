"""
mcp_client.py: starts every MCP server in mcp_servers.json ONCE, keeps it running, and returns
its tools as LangChain tools, so the agent can use them like our own tools.

Why keep the servers running: `client.get_tools()` (the simple way) starts a NEW server process
for every single tool call ("A new session will be created for each tool call"), which is slow.
Here each server gets one session that stays open until my_claude exits.

async: MCP talks to each server over a pipe (stdio), and the adapter's API is async.
"""

from contextlib import AsyncExitStack

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

from my_claude.mcp.mcp_config import load_mcp_configs
from my_claude.observability.logger import get_logger

logger = get_logger(__name__)


async def get_mcp_tools(stack: AsyncExitStack) -> list:
    """Start each configured MCP server once and return all their tools.

    stack: an AsyncExitStack that main.py keeps open for the whole run. Each server's session is
    added to it, so the servers stay up between questions and are all closed on exit.
    A server that fails to start is skipped with a warning; my_claude still starts.
    """
    configs = load_mcp_configs()
    logger.info(f"Connecting to MCP servers: {list(configs.keys())}")
    client = MultiServerMCPClient(configs)

    tools = []
    for name in configs:
        try:
            # Start the server + initialize handshake; stays open until the stack closes.
            session = await stack.enter_async_context(client.session(name))
            # tool_name_prefix: name each tool "<server>_<tool>" (filesystem_read_file,
            # github_create_issue). Without it, the filesystem server's read_file / write_file /
            # list_directory have the SAME names as our own tools, and one silently replaces the other.
            server_tools = await load_mcp_tools(session, server_name=name, tool_name_prefix=True)
        except Exception as e:  # no Node.js, no internet, bad config...: skip this server only
            logger.warning(f"MCP server '{name}' could not start, skipping its tools: {e}")
            continue
        logger.info(f"MCP server '{name}': {len(server_tools)} tools")
        tools.extend(server_tools)

    logger.info(f"Loaded {len(tools)} tools from MCP servers")
    return tools
