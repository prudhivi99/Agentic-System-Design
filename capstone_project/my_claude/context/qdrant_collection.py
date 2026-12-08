"""
qdrant_collection.py: one place that decides the Qdrant collection name.

Why: Qdrant Cloud is ONE shared server, unlike ChromaDB, which makes a .chromadb/ folder in each
project. So the name must say WHICH project and WHICH mode, or:
  1. semantic and hybrid would share a collection, and hybrid crashes on a semantic one
     (it has no sparse/BM25 vectors);
  2. every project would share a collection, and my_claude in project B answers about project A.

    collection_name("hybrid")  ->  "codebase_sample_project_1a2b3c_hybrid"
                                    base     folder name     path   mode
                                                             hash

The 6-character hash of the full path keeps two folders with the same name apart
(e.g. ~/work/api and ~/personal/api).

Not run directly. Used by the Qdrant indexers and retrievers.
"""

import hashlib
import re
from pathlib import Path

from my_claude.config import config


def collection_name(mode: str, repo_path: str | None = None) -> str:
    """Qdrant collection for this project + mode ("semantic" or "hybrid").

    repo_path defaults to the current folder: my_claude indexes the folder you run it from,
    so the indexer and the retriever end up with the same name.
    """
    path = Path(repo_path or Path.cwd()).resolve()
    folder = re.sub(r"[^A-Za-z0-9_-]", "_", path.name) or "root"
    path_hash = hashlib.sha1(str(path).encode()).hexdigest()[:6]
    base = config["qdrant"]["collection_name"]
    return f"{base}_{folder}_{path_hash}_{mode}"
