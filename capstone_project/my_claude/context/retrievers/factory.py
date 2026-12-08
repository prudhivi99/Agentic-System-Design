from my_claude.config import config
from my_claude.observability.logger import get_logger


logger = get_logger(__name__)




def get_retriever():
   mode = config["rag"]["mode"]
   provider = config["vector_store"]["provider"]


   if mode == "hybrid" and provider == "qdrant":
       from .hybrid_qdrant import retrieve
   elif provider == "qdrant":
       from .semantic_qdrant import retrieve
   else:
       if mode == "hybrid":
           logger.warning("rag.mode is hybrid but Chroma has no BM25: using semantic Chroma")
       from .semantic_chroma import retrieve


   return retrieve
