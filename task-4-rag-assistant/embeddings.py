"""Local embedding model: turns text into 384-number vectors.

This is the all-MiniLM-L6-v2 sentence-transformer in the ONNX form bundled with
ChromaDB. It needs no API key and no PyTorch. About 80 MB is downloaded on first use.
"""

from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
from langchain_core.embeddings import Embeddings

MODEL_NAME = "all-MiniLM-L6-v2"


class LocalEmbeddings(Embeddings):
    """Adapts the model to LangChain. Documents and queries must use the same model."""

    def __init__(self) -> None:
        self._model = ONNXMiniLM_L6_V2()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[float(value) for value in vector] for vector in self._model(texts)]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]
