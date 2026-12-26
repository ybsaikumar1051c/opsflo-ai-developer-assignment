"""Finds the chunks most similar to a question."""

from langchain_chroma import Chroma
from pydantic import BaseModel

TOP_K = 5
# Chunks below this cosine similarity are treated as irrelevant. If none remain,
# the question is refused without calling the LLM. In trials, unrelated questions scored
# at most 0.15 and the weakest supported question scored 0.29.
MIN_SIMILARITY = 0.20


class RetrievedChunk(BaseModel):
    chunk_id: str
    source: str
    similarity: float
    text: str


def retrieve(
    store: Chroma, question: str, k: int = TOP_K, min_similarity: float = MIN_SIMILARITY
) -> list[RetrievedChunk]:
    results = store.similarity_search_with_score(question, k=k)
    chunks = [
        RetrievedChunk(
            chunk_id=document.metadata["chunk_id"],
            source=document.metadata["source"],
            similarity=round(1 - distance, 3),  # Chroma returns cosine distance
            text=document.page_content,
        )
        for document, distance in results
    ]
    return [chunk for chunk in chunks if chunk.similarity >= min_similarity]
