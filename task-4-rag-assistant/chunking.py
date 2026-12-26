"""Splits documents into chunks small enough to retrieve precisely."""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 500  # characters
CHUNK_OVERLAP = 50


def split_documents(documents: list[Document]) -> list[Document]:
    # Tries to split between sections first, then lines, sentences and words.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    for document in documents:
        for number, chunk in enumerate(splitter.split_documents([document]), start=1):
            chunk.metadata["chunk_id"] = f"{document.metadata['source']}#{number}"
            chunks.append(chunk)
    return chunks
