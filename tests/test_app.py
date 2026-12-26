"""Runs the web page without a browser. The API key is blank, so no LLM is called."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).parent.parent / "app.py")


@pytest.fixture
def app(monkeypatch):
    monkeypatch.setenv("LLM_API_KEY", "")
    return AppTest.from_file(APP, default_timeout=60).run()


def submit_complaint(app, text):
    app.text_area[0].set_value(text)
    return app.button[0].click().run()


def ask(app, question):
    app.text_input[0].set_value(question)
    return app.button[1].click().run()


def test_complaint_is_classified_and_saved(app):
    submit_complaint(app, "Motor wiring is damaged")
    assert not app.exception
    assert [metric.value for metric in app.metric] == ["Electrical", "High"]
    assert len(app.dataframe[0].value) == 1


def test_visitors_do_not_share_complaints(app):
    submit_complaint(app, "Motor wiring is damaged")
    other = AppTest.from_file(APP, default_timeout=60).run()
    assert not other.exception
    assert len(other.dataframe) == 0


def test_empty_input_is_rejected(app):
    submit_complaint(app, "  ")
    assert len(app.error) == 1
    ask(app, "  ")
    assert len(app.error) == 1
    assert not app.exception


def test_chunks_are_shown_when_the_llm_is_unavailable(app):
    ask(app, "Why is the conveyor belt vibrating?")
    assert not app.exception
    assert "not available" in app.error[0].value
    assert any("troubleshooting.txt" in expander.label for expander in app.expander)


def test_unrelated_question_is_refused(app):
    ask(app, "Who invented the telephone?")
    assert not app.exception
    assert "does not contain enough information" in app.warning[0].value


def test_visitor_request_limit(app):
    app.session_state["requests"] = 20
    submit_complaint(app, "Motor wiring is damaged")
    assert "limit" in app.warning[0].value
    assert len(app.metric) == 0
