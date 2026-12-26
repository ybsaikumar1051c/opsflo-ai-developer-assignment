"""Entry point: question -> retrieval -> grounded answer, with every step logged."""

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from pydantic import BaseModel, Field

from embeddings import LocalEmbeddings
from llm_handler import Answer, LLMError, generate_answer
from retriever import RetrievedChunk, retrieve
from vector_store import open_vector_store

LOG_PATH = Path(__file__).parent / "logs" / "retrieval_logs.json"


class QueryLog(BaseModel):
    timestamp: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    )
    question: str
    retrieved_chunks: list[RetrievedChunk]
    answer: Answer | None = None
    error: str | None = None


def ask(store: Chroma, question: str, retrieve_only: bool = False) -> QueryLog:
    """Run the question-answering stage for one question."""
    entry = QueryLog(question=question, retrieved_chunks=retrieve(store, question))
    if not retrieve_only:
        try:
            entry.answer = generate_answer(question, entry.retrieved_chunks)
        except LLMError as error:
            # Keep the retrieved chunks: they are still useful to the user.
            entry.error = str(error)
    return entry


def save_log(entry: QueryLog, path: Path = LOG_PATH) -> None:
    """Append one entry to the JSON log file."""
    entries = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    entries.append(entry.model_dump(mode="json"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def format_result(entry: QueryLog) -> str:
    lines = [f"QUESTION: {entry.question}", "", "RETRIEVED CHUNKS:"]
    if not entry.retrieved_chunks:
        lines.append("  (none were similar enough to the question)")
    for number, chunk in enumerate(entry.retrieved_chunks, start=1):
        lines.append(f"  [{number}] {chunk.chunk_id}  similarity {chunk.similarity:.3f}")
        lines.extend(f"      {line}" for line in chunk.text.splitlines() if line)
    if entry.answer:
        lines += ["", "ANSWER:", entry.answer.text]
        if entry.answer.cited_chunk_ids:
            lines.append(f"Sources: {', '.join(entry.answer.cited_chunk_ids)}")
    if entry.error:
        lines += ["", f"ERROR: {entry.error}"]
    return "\n".join(lines)


def read_questions(args: argparse.Namespace):
    if args.file:
        yield from args.file.read_text(encoding="utf-8").splitlines()
    elif args.question:
        yield args.question
    else:
        print("Ask a maintenance question. Press Enter on an empty line to quit.")
        while True:
            try:
                question = input("\nQuestion: ")
            except EOFError:
                return
            if not question.strip():
                return
            yield question


def main() -> int:
    parser = argparse.ArgumentParser(description="Maintenance RAG assistant")
    parser.add_argument("question", nargs="?", help="question text (prompts if omitted)")
    parser.add_argument("--file", type=Path, help="answer a text file, one question per line")
    parser.add_argument("--retrieve-only", action="store_true", help="show chunks, skip the LLM")
    parser.add_argument("--log", type=Path, default=LOG_PATH, help="JSON log file")
    args = parser.parse_args()

    load_dotenv(Path(__file__).parent / ".env")
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s: %(message)s")
    # Windows consoles may default to an encoding that cannot print every character.
    sys.stdout.reconfigure(encoding="utf-8")

    failed = False
    try:
        store = open_vector_store(LocalEmbeddings())
        for question in read_questions(args):
            if not question.strip():
                continue
            entry = ask(store, question.strip(), args.retrieve_only)
            print(format_result(entry), end="\n\n")
            save_log(entry, args.log)
            failed = failed or entry.error is not None
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
