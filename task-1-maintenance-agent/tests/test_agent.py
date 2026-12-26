"""Offline tests: the LLM is replaced by a fake client, so no API key is needed."""

import sqlite3
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

sys.path.insert(0, str(Path(__file__).parent.parent))

import classifier
from database import list_complaints, save_complaint
from main import process_complaint
from models import Category, ComplaintRecord, Priority

VALID = '{"category": "Mechanical", "priority": "Medium", "explanation": "Belt noise."}'
INVALID = '{"category": "Mechanical", "priority": "Critical", "explanation": "Bad."}'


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


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(classifier.time, "sleep", lambda seconds: None)


@pytest.mark.parametrize(
    "text, category, priority",
    [
        ("Motor wiring is damaged", "Electrical", "High"),
        ("Conveyor belt is making noise", "Mechanical", "Medium"),
        ("Temperature sensor is not responding", "Sensor", "Medium"),
        ("Machine has stopped due to overheating", "Unknown", "High"),
        ("Something is wrong with the machine", "Unknown", "Medium"),
        ("Paint is slightly scratched", "Unknown", "Low"),
        ("The wireless router is slow", "Unknown", "Medium"),
    ],
)
def test_rules(text, category, priority):
    result = classifier.classify_with_rules(text)
    assert (result.category.value, result.priority.value) == (category, priority)


def test_llm_valid_output():
    result = classifier.classify_with_llm("belt noise", FakeClient(VALID))
    assert (result.category, result.priority) == (Category.MECHANICAL, Priority.MEDIUM)


def test_llm_retries_when_priority_is_not_allowed():
    client = FakeClient(INVALID, VALID)
    assert classifier.classify_with_llm("belt noise", client).priority == Priority.MEDIUM
    assert client.calls == 2


def test_llm_retries_rate_limit_but_not_bad_key():
    client = FakeClient(ApiError(429), VALID)
    classifier.classify_with_llm("belt noise", client)
    assert client.calls == 2

    client = FakeClient(ApiError(403), VALID)
    with pytest.raises(ApiError):
        classifier.classify_with_llm("belt noise", client)
    assert client.calls == 1


def test_falls_back_to_rules_when_llm_fails(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "test")
    monkeypatch.setattr(classifier.genai, "Client", lambda **kwargs: FakeClient(ApiError(403)))
    result, method = classifier.classify("Motor wiring is damaged")
    assert (result.category, method) == (Category.ELECTRICAL, "rules")


def test_workflow_stores_record(tmp_path):
    db = tmp_path / "test.db"
    text = "Belt broken'); DROP TABLE maintenance_complaints;--"
    record = process_complaint(text, use_llm=False, db_path=db)
    assert record.id == 1
    assert list_complaints(db) == [record]
    assert record.complaint == text


@pytest.mark.parametrize("text", ["", "   ", "x" * 2001])
def test_invalid_input_is_rejected_and_not_stored(text, tmp_path):
    db = tmp_path / "test.db"
    with pytest.raises(ValidationError):
        process_complaint(text, use_llm=False, db_path=db)
    assert list_complaints(db) == []


def test_database_rejects_values_outside_the_allowed_set(tmp_path):
    record = ComplaintRecord.model_construct(
        complaint="x", category="Plumbing", priority="High",
        explanation="x", classified_by="llm", created_at="now",
    )
    with pytest.raises(sqlite3.IntegrityError):
        save_complaint(record, tmp_path / "test.db")
