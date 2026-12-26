"""Tests use the real embedding model and vector database, but a fake LLM."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

import llm_handler
from chunking import CHUNK_SIZE, split_documents
from document_loader import load_documents
from embeddings import LocalEmbeddings
from llm_handler import NO_ANSWER, LLMError, generate_answer
from main import QueryLog, save_log
from retriever import RetrievedChunk, retrieve
from vector_store import open_vector_store

CHUNKS = [
    RetrievedChunk(chunk_id="a.txt#1", source="a.txt", similarity=0.8, text="Stop the belt."),
    RetrievedChunk(chunk_id="b.txt#2", source="b.txt", similarity=0.6, text="Check tension."),
]


class ApiError(Exception):
    def __init__(self, code):
        self.code = code


class FakeClient:
    """Returns (or raises) the given responses in order."""

    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = 0
        self.models = self

    def generate_content(self, **kwargs):
        self.calls += 1
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return SimpleNamespace(text=response)


def reply(answerable, answer, cited):
    return json.dumps({"answerable": answerable, "answer": answer, "cited_chunks": cited})


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(llm_handler.time, "sleep", lambda seconds: None)


@pytest.fixture(scope="session")
def embeddings():
    return LocalEmbeddings()


@pytest.fixture(scope="session")
def store(embeddings, tmp_path_factory):
    return open_vector_store(embeddings, db_dir=tmp_path_factory.mktemp("db"))


def test_chunks_are_small_and_uniquely_identified():
    chunks = split_documents(load_documents())
    assert all(len(chunk.page_content) <= CHUNK_SIZE for chunk in chunks)
    ids = [chunk.metadata["chunk_id"] for chunk in chunks]
    assert len(ids) == len(set(ids))


def test_missing_documents_are_reported(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_documents(tmp_path)


@pytest.mark.parametrize(
    "question, passage",
    [
        ("How do I inspect a conveyor belt?", "Look for cuts, frayed edges"),
        ("Why is the conveyor belt vibrating?", "Likely causes are uneven belt tension"),
        ("What should I do before starting a repair?", "Fit your personal padlock"),
        ("The pump sounds like it has gravel in it", "Cavitation sounds like gravel"),
        ("Can I use water on an electrical fire?", "Never use water"),
        ("What are the monthly maintenance tasks?", "Monthly tasks"),
    ],
)
def test_supporting_passage_is_retrieved(store, question, passage):
    assert any(passage in chunk.text for chunk in retrieve(store, question))


def test_unrelated_question_retrieves_nothing(store):
    assert retrieve(store, "Who invented the telephone?") == []


def test_index_is_reused_until_a_document_changes(embeddings, tmp_path, monkeypatch):
    documents = tmp_path / "docs"
    documents.mkdir()
    (documents / "a.txt").write_text("Pump manual\n\nOpen the valve.")
    calls = []
    original = embeddings.embed_documents
    monkeypatch.setattr(
        embeddings, "embed_documents", lambda texts: calls.append(1) or original(texts)
    )

    open_vector_store(embeddings, documents, tmp_path / "db")
    open_vector_store(embeddings, documents, tmp_path / "db")
    assert len(calls) == 1

    (documents / "a.txt").write_text("Pump manual\n\nClose the valve.")
    changed = open_vector_store(embeddings, documents, tmp_path / "db")
    assert len(calls) == 2
    assert "Close" in changed.get()["documents"][0]
    assert len(changed.get()["ids"]) == 1  # the old chunk is gone


def test_answer_lists_the_cited_chunks():
    answer = generate_answer("q", CHUNKS, FakeClient(reply(True, "Check tension.", [2, 2])))
    assert answer.answerable
    assert answer.cited_chunk_ids == ["b.txt#2"]


@pytest.mark.parametrize(
    "response",
    [reply(False, "", []), reply(True, "Made up.", []), reply(True, "Made up.", [0, 9])],
    ids=["model refuses", "no citation", "citation does not exist"],
)
def test_ungrounded_answers_are_refused(response):
    answer = generate_answer("q", CHUNKS, FakeClient(response))
    assert not answer.answerable
    assert answer.text == NO_ANSWER


def test_llm_is_not_called_without_chunks():
    client = FakeClient()
    assert generate_answer("q", [], client).text == NO_ANSWER
    assert client.calls == 0


def test_temporary_errors_are_retried_and_permanent_ones_are_not():
    client = FakeClient(ApiError(503), "not json", reply(True, "Stop.", [1]))
    assert generate_answer("q", CHUNKS, client).answerable
    assert client.calls == 3

    client = FakeClient(ApiError(403))
    with pytest.raises(LLMError):
        generate_answer("q", CHUNKS, client)
    assert client.calls == 1


def test_log_entries_are_appended(tmp_path):
    path = tmp_path / "logs" / "log.json"
    save_log(QueryLog(question="first", retrieved_chunks=CHUNKS), path)
    save_log(QueryLog(question="second", retrieved_chunks=[]), path)
    entries = json.loads(path.read_text(encoding="utf-8"))
    assert [entry["question"] for entry in entries] == ["first", "second"]
    assert entries[0]["retrieved_chunks"][0]["text"] == "Stop the belt."
