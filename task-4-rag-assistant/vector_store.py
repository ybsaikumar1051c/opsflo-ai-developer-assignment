"""Stores chunk embeddings in ChromaDB and keeps them in step with the documents."""

import hashlib
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from chunking import split_documents
from document_loader import DOCUMENTS_DIR, load_documents
from embeddings import MODEL_NAME

VECTOR_DB_DIR = Path(__file__).parent / "vector_db"
COLLECTION_NAME = "maintenance_documents"


def _fingerprint(chunks: list[Document]) -> str:
    """Changes whenever the documents, chunk settings or embedding model change."""
    digest = hashlib.sha256(MODEL_NAME.encode())
    for chunk in chunks:
        digest.update(f"\0{chunk.metadata['chunk_id']}\0{chunk.page_content}".encode())
    return digest.hexdigest()


def open_vector_store(
    embeddings: Embeddings,
    documents_dir: Path = DOCUMENTS_DIR,
    db_dir: Path = VECTOR_DB_DIR,
) -> Chroma:
    """Open the stored index, re-embedding only if something has changed."""
    db_dir.mkdir(parents=True, exist_ok=True)
    chunks = split_documents(load_documents(documents_dir))
    store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(db_dir),
        collection_metadata={"hnsw:space": "cosine"},
    )

    marker = db_dir / "fingerprint.txt"
    fingerprint = _fingerprint(chunks)
    if not marker.exists() or marker.read_text() != fingerprint:
        # Remove the marker first, so an interrupted rebuild is repeated next time.
        marker.unlink(missing_ok=True)
        store.reset_collection()
        store.add_documents(chunks, ids=[chunk.metadata["chunk_id"] for chunk in chunks])
        marker.write_text(fingerprint)
    return store
