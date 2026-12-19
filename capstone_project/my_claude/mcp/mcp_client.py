"""
mcp_client.py: starts every MCP server in mcp_servers.json and returns their tools as
LangChain tools, so the agent can use them like our own tools.

async: MCP talks to each server over a pipe (stdio), and the adapter's API is async.
"""

from langchain_mcp_adapters.client import MultiServerMCPClient

from my_claude.mcp.mcp_config import load_mcp_configs
from my_claude.observability.logger import get_logger

logger = get_logger(__name__)


async def get_mcp_tools() -> list:
    """Connect to all configured MCP servers and return their tools."""
    configs = load_mcp_configs()
    logger.info(f"Connecting to MCP servers: {list(configs.keys())}")
    # tool_name_prefix: name each tool "<server>_<tool>" (filesystem_read_file, github_create_issue).
    # Without it, the filesystem server's read_file / write_file / append_file / list_directory
    # have the SAME names as our own tools, and the MCP one silently replaces ours.
    client = MultiServerMCPClient(configs, tool_name_prefix=True)
    tools = await client.get_tools()
    logger.info(f"Loaded {len(tools)} tools from MCP servers")
    return tools
