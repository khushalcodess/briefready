import pytest
from fastapi.testclient import TestClient

from app import reply as reply_mod
from app.main import app

client = TestClient(app)

SECTIONS = [
    {"key": "deadline", "title": "Deadline", "status": "to_be_confirmed"},
    {"key": "budget", "title": "Budget", "status": "to_be_confirmed"},
    {"key": "deliverables", "title": "Deliverables", "status": "confirmed"},
]
REPLY = "Hi! I need it by 20 December. Budget is Rs 15,000."


@pytest.fixture(autouse=True)
def clear_limit():
    reply_mod._hits.clear()


def post(text=REPLY, sections=SECTIONS):
    return client.post("/reply", json={"reply_text": text, "sections": sections})


def test_verified_quote_confirms_section(monkeypatch):
    monkeypatch.setattr(reply_mod, "call_llm", lambda m: {"answers": [
        {"key": "deadline", "value": "Due on 20 December", "quote": "by 20 December", "specific": True}]})
    r = post().json()
    assert [u["key"] for u in r["updates"]] == ["deadline"]
    u = r["updates"][0]
    assert REPLY[u["start"]:u["end"]] == "by 20 December"
    assert [s["key"] for s in r["still_open"]] == ["budget"]


def test_invented_quote_is_rejected(monkeypatch):
    monkeypatch.setattr(reply_mod, "call_llm", lambda m: {"answers": [
        {"key": "budget", "value": "Rs 50,000", "quote": "budget is Rs 50,000", "specific": True}]})
    r = post().json()
    assert r["updates"] == []
    assert r["rejected"][0]["key"] == "budget"


def test_vague_answer_stays_open(monkeypatch):
    monkeypatch.setattr(reply_mod, "call_llm", lambda m: {"answers": [
        {"key": "deadline", "value": "soon", "quote": "by 20 December", "specific": False}]})
    r = post().json()
    assert r["updates"] == []
    assert any(s["key"] == "deadline" and "vague" in s["reason"] for s in r["still_open"])


def test_unknown_and_confirmed_keys_are_ignored(monkeypatch):
    monkeypatch.setattr(reply_mod, "call_llm", lambda m: {"answers": [
        {"key": "deliverables", "value": "x", "quote": "I need it", "specific": True},
        {"key": "made_up", "value": "x", "quote": "I need it", "specific": True}]})
    assert post().json()["updates"] == []


def test_quote_match_ignores_case_and_curly_quotes():
    assert reply_mod.find_quote("He said \u201cBy  Friday\u201d ok", '"by friday"') is not None
    assert reply_mod.find_quote("abc", "xyz") is None


def test_too_short_reply_is_rejected():
    assert post(text="ok").status_code == 422


def test_ai_failure_gives_503(monkeypatch):
    def boom(m):
        raise reply_mod.ReplyLLMError("The AI service did not respond.")
    monkeypatch.setattr(reply_mod, "call_llm", boom)
    assert post().status_code == 503


def test_nothing_open_returns_empty(monkeypatch):
    r = post(sections=[SECTIONS[2]]).json()
    assert r["updates"] == [] and r["still_open"] == []