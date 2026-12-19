from pathlib import Path

from langchain.agents.middleware import SummarizationMiddleware
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver

from my_claude.config import config
from my_claude.llm.factory import get_llm
from my_claude.observability.logger import get_logger

logger = get_logger(__name__)


def get_checkpointer_db_path() -> str:
    db_path = config["memory"]["db_path"]
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    logger.info(f"Using SQLite checkpointer at {db_path}")
    return db_path


def get_checkpointer() -> AsyncSqliteSaver:
    """Async SQLite checkpointer. Use it as `async with get_checkpointer() as cp:`."""
    return AsyncSqliteSaver.from_conn_string(get_checkpointer_db_path())


def get_summarization_middleware() -> SummarizationMiddleware:
    return SummarizationMiddleware(
        model=get_llm(),
        trigger=("tokens", config["memory"]["summarize_at_tokens"]),
        keep=("messages", config["memory"]["keep_last_messages"]),
    )
