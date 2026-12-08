import os
from pathlib import Path
from dotenv import load_dotenv
from rich.console import Console
from rich.prompt import Prompt
from rich.markdown import Markdown


from my_claude.config import config
from my_claude.context.indexers.factory import get_indexer, get_index_inspector
from my_claude.llm.factory import get_llm, get_embedder
from my_claude.observability.logger import get_logger
from my_claude.agent.orchestrator import handle_query



# Load .env before anything else
load_dotenv()
console = Console()
logger = get_logger(__name__)


def get_or_create_index():
 """Load the existing index, or build it from the current folder.

 config.yaml picks which indexer runs (Chroma, Qdrant semantic or Qdrant hybrid).
 Each indexer reuses an index that already has data, so only the first run is slow.
 """
 repo_path = str(Path.cwd())
 logger.info(f"Loading or building index for: {repo_path}")
 console.print(f"[dim]Loading index for {repo_path}...[/dim]")
 index_codebase = get_indexer()
 return index_codebase(repo_path)




def initialize():
 """Bootstrap LLM, embedder, and index before the REPL starts."""
 llm = get_llm()
 embedder = get_embedder()
 console.print(f"[dim]LLM: {config['llm']['provider']} / {config['llm']['model']}[/dim]")
 console.print(f"[dim]Embedder: {config['embeddings']['provider']} / {config['embeddings']['model']}[/dim]")


 store = config["vector_store"]["provider"]
 mode = config["rag"]["mode"] if store == "qdrant" else "semantic"
 console.print(f"[dim]Vector store: {store} / {mode}[/dim]")
 index = get_or_create_index()
 console.print("[green]✓ Ready[/green]\n")
 return llm, embedder, index


def run():
 logger.info("Starting My Claude")
 console.print("\n[bold blue]My Claude[/bold blue] — RAG-powered code assistant")


 llm, embedder, index = initialize()
 console.print("Type [bold]'/exit'[/bold] to quit\n")


 while True:
     user_input = Prompt.ask("[bold green]>[/bold green]")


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
         response = handle_query(question)
         # Markdown(): render the LLM's markdown (code blocks, bold, lists). Printing the raw string
         # would treat "[word]" in code as rich markup tags: code vanishes or a MarkupError crashes.
         console.print(Markdown(response))
     elif user_input == "/show_semantic_index":
         logger.info("Showing semantic index")
         show_index = get_index_inspector()  # Chroma or Qdrant version, from config.yaml
         show_index(index)
     else:
         logger.warning(f"Unknown command received: {user_input}")
         console.print("[yellow]Unknown command. Try:[/yellow]")
         console.print("  [bold]/ask <question>[/bold]       — ask a question about the codebase")
         console.print("  [bold]/show_semantic_index[/bold]  — show all chunks in the index")
         console.print("  [bold]/exit[/bold]                 — quit")


if __name__ == "__main__":
 run()
