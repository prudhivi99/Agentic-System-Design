from langchain.agents import create_agent

from my_claude.agent.tools import search_codebase
from my_claude.llm.factory import get_llm
from my_claude.mcp.mcp_client import get_mcp_tools
from my_claude.memory.short_term import get_summarization_middleware
from my_claude.observability.logger import get_logger
from my_claude.tools.filesystem_tools import (
    append_file,
    file_exists,
    list_directory,
    read_file,
    write_file,
)
from my_claude.tools.terminal_tools import run_command, run_in_directory

logger = get_logger(__name__)


SYSTEM_PROMPT = """You are a senior software engineer with deep knowledge of the codebase.
Always use the search_codebase tool before answering any question.
Reference specific file names, function names and line numbers in your answers.
If you cannot find the answer in the codebase, say so explicitly."""


async def build_agent(checkpointer, mcp_stack):
    """Create the agent once at start-up: our tools + MCP tools + memory (with summarization).

    async because loading MCP tools means starting the MCP servers and asking them for
    their tool lists, which is async. mcp_stack keeps those servers running until exit.
    """
    llm = get_llm()
    mcp_tools = await get_mcp_tools(mcp_stack)
    tools = [
        search_codebase,
        run_command,
        run_in_directory,
        read_file,
        write_file,
        append_file,
        list_directory,
        file_exists,
        *mcp_tools,
    ]
    logger.info(f"Agent tools: {[t.name for t in tools]}")

    return create_agent(
        llm,
        tools=tools,
        system_prompt=SYSTEM_PROMPT,
        checkpointer=checkpointer,
        middleware=[get_summarization_middleware()],  # summarize old messages (short-term memory)
    )
