"""
logger.py: one place to create loggers.

Why: libraries like openai and httpcore log a lot. We keep THEIR logs at WARNING (quiet) and
OUR loggers at DEBUG (everything), so we only see what our own code is doing.

Not run directly. Use it like:  logger = get_logger(__name__)
"""

import logging

# Root logger at WARNING: hides noisy third-party library logs (OpenAI, httpcore etc.)
logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


def get_logger(name: str) -> logging.Logger:
    # Our own loggers run at DEBUG; only third-party libraries are quieted
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    return logger
