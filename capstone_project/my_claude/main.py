import asyncio
from contextlib import AsyncExitStack
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown
from rich.prompt import Prompt

# Load .env before anything else
load_dotenv(Path(__file__).parent.parent / ".env")

from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from my_claude.agent.factory import build_agent
from my_claude.agent.orchestrator import handle_query
from my_claude.config import config
from my_claude.context.indexers.factory import get_indexer, get_index_inspector
from my_claude.llm.factory import get_embedder, get_llm
from my_claude.memory.session import get_current_session, new_session, switch_session
from my_claude.memory.short_term import get_checkpointer_db_path
from my_claude.observability.logger import get_logger

console = Console()
logger = get_logger(__name__)


def get_or_create_index():
    repo_path = str(Path.cwd())
    logger.info(f"Checking index for: {repo_path}")
    console.print(f"[dim]Checking index for {repo_path}...[/dim]")
    return get_indexer()(repo_path)


async def initialize(checkpointer, mcp_stack):
    """Bootstrap LLM, embedder, index, agent (with MCP tools) and session before the REPL starts."""
    llm = get_llm()
    embedder = get_embedder()
    console.print(f"[dim]LLM: {config['llm']['provider']} / {config['llm']['model']}[/dim]")
    console.print(f"[dim]Embedder: {config['embeddings']['provider']} / {config['embeddings']['model']}[/dim]")

    index = get_or_create_index()
    agent = await build_agent(checkpointer, mcp_stack)  # built ONCE, reused for every /ask
    session_id = get_current_session()
    console.print(f"[dim]Session: {session_id}[/dim]")
    console.print("[green]✓ Ready[/green]\n")
    return llm, embedder, index, agent, session_id


async def _run_async():
    logger.info("Starting My Claude")
    console.print("\n[bold blue]My Claude[/bold blue] — RAG-powered code assistant")

    # One SQLite connection and one session per MCP server for the whole run.
    # `async with` closes them all on exit (also on Ctrl+C), so the MCP server processes stop too.
    async with (
        AsyncSqliteSaver.from_conn_string(get_checkpointer_db_path()) as checkpointer,
        AsyncExitStack() as mcp_stack,
    ):
        llm, embedder, index, agent, session_id = await initialize(checkpointer, mcp_stack)
        console.print("Type [bold]'/exit'[/bold] to quit\n")

        while True:
            try:
                user_input = Prompt.ask("[bold green]>[/bold green]")
            except (KeyboardInterrupt, EOFError):  # Ctrl+C / Ctrl+D at the prompt = /exit
                console.print("\n[dim]Goodbye![/dim]")
                break

            if not user_input.strip():
                continue
            if user_input.lower() in ("/exit", "/quit"):
                logger.info("Shutting down")
                console.print("[dim]Goodbye![/dim]")
                break
            elif user_input.startswith("/ask "):
                question = user_input.removeprefix("/ask ").strip()
                logger.info(f"Ask command received: {question}")
                console.print(f"[dim]Searching for: {question}...[/dim]")
                response = await handle_query(agent, question, session_id)
                # Markdown(): render the LLM's markdown (code blocks, bold, lists). Printing the raw string
                # would treat "[word]" in code as rich markup tags: code vanishes or a MarkupError crashes.
                console.print(Markdown(response))
            elif user_input == "/new_session":
                session_id = new_session()
                console.print(f"[green]New session started: {session_id}[/green]")
            elif user_input.startswith("/switch "):
                target = user_input.removeprefix("/switch ").strip()
                session_id = switch_session(target)
                console.print(f"[green]Switched to session: {session_id}[/green]")
            elif user_input == "/session":
                console.print(f"[dim]Current session: {session_id}[/dim]")
            elif user_input == "/show_index":
                logger.info("Showing index")
                get_index_inspector()(index)
            else:
                logger.warning(f"Unknown command received: {user_input}")
                console.print("[yellow]Unknown command. Try:[/yellow]")
                console.print("  [bold]/ask <question>[/bold]          — ask a question about the codebase")
                console.print("  [bold]/show_index[/bold]              — show all chunks in the index")
                console.print("  [bold]/new_session[/bold]             — start a fresh conversation")
                console.print("  [bold]/switch <session_id>[/bold]     — resume a past session")
                console.print("  [bold]/session[/bold]                 — show current session id")
                console.print("  [bold]/exit[/bold]                    — quit")


def run():
    try:
        asyncio.run(_run_async())
    except KeyboardInterrupt:  # Ctrl+C while a question is running: stop without a traceback
        console.print("\n[dim]Stopped. Goodbye![/dim]")


if __name__ == "__main__":
    run()
