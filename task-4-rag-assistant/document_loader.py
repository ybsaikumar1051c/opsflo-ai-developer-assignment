"""Loads the maintenance documents and records where each one came from."""

from pathlib import Path

from langchain_core.documents import Document

DOCUMENTS_DIR = Path(__file__).parent / "documents"


def load_documents(directory: Path = DOCUMENTS_DIR) -> list[Document]:
    documents = []
    for path in sorted(directory.glob("*.txt")):
        text = path.read_text(encoding="utf-8").strip()
        if text:
            # The first line of each file is its title.
            metadata = {"source": path.name, "title": text.splitlines()[0]}
            documents.append(Document(page_content=text, metadata=metadata))
    if not documents:
        raise FileNotFoundError(f"No .txt documents with content found in {directory}")
    return documents
