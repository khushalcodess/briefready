import asyncio
from fastapi.testclient import TestClient
from app import main
from app.llm import LLMError, parse_llm_json
from app.pipeline import analyze
from app.schemas import Item, LLMOutput

REQ = "Build a modern website quickly"


def run(coro):
    return asyncio.run(coro)


def fake_llm(items):
    async def f(text):
        return LLMOutput(items=items)
    return f


def test_rules_only_mode_flags_vague_and_missing():
    r = run(analyze(REQ, None))
    assert r.mode == "rules_only"
    labels = {(i.category, i.label) for i in r.items}
    assert ("style", "Unclear") in labels or ("deadline", "Unclear") in labels
    assert ("budget", "Missing") in labels and ("scope", "Missing") in labels
    assert r.questions, "client questions should be generated"
    assert all(i.quote is None or i.quote in r.original_text for i in r.items)


def test_hallucinated_quote_never_reaches_brief():
    llm = fake_llm([
        Item(label="Confirmed", category="deliverable", statement="A website.", quote="Build a modern website"),
        Item(label="Confirmed", category="scope", statement="A 10-page site with a blog.", quote="10-page site with a blog"),
    ])
    r = run(analyze(REQ, llm))
    assert r.mode == "ai"
    scope = next(s for s in r.brief if s.key == "scope")
    assert scope.value == "To be confirmed"
    assert "10-page" not in " ".join(s.value for s in r.brief)
    assert any("downgraded" in w for w in r.warnings)
    deliverable = next(s for s in r.brief if s.key == "deliverable")
    assert deliverable.status == "confirmed" and deliverable.quotes == ["Build a modern website"]


def test_llm_failure_falls_back_to_rules():
    async def broken(text):
        raise LLMError("down")
    r = run(analyze(REQ, broken))
    assert r.mode == "rules_only" and any("unavailable" in w for w in r.warnings)


def test_missing_decisions_are_added_even_if_llm_forgets():
    llm = fake_llm([Item(label="Confirmed", category="deliverable", statement="A website.", quote="website")])
    r = run(analyze(REQ, llm))
    cats = {i.category for i in r.items if i.label == "Missing"}
    assert {"budget", "scope", "content", "done_criteria"} <= cats


def test_complete_request_has_confirmed_fields():
    text = ("I need a 5-page website for my bakery with a contact form. I will send the photos. "
            "Please finish by 20 December. Budget is Rs 15000.")
    llm = fake_llm([
        Item(label="Confirmed", category="scope", statement="Five pages.", quote="5-page website"),
        Item(label="Confirmed", category="feature", statement="A contact form.", quote="contact form"),
        Item(label="Confirmed", category="deadline", statement="Finish by 20 December.", quote="finish by 20 December"),
        Item(label="Confirmed", category="budget", statement="Budget is Rs 15000.", quote="Budget is Rs 15000"),
    ])
    r = run(analyze(text, llm))
    by = {s.key: s for s in r.brief}
    assert by["deadline"].status == "confirmed" and by["budget"].status == "confirmed"
    assert by["style"].value == "To be confirmed"


def test_parse_llm_json_handles_fences_and_bad_labels():
    raw = '```json\n{"items":[{"label":"confirmed","category":"Pages","statement":"x","quote":"y"}]}\n```'
    out = parse_llm_json(raw)
    assert out.items[0].label == "Confirmed" and out.items[0].category == "scope"


def test_api_endpoints(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    c = TestClient(main.app)
    assert c.get("/health").json()["status"] == "ok"
    assert len(c.get("/examples").json()["examples"]) >= 8
    r = c.post("/analyze", json={"text": REQ})
    assert r.status_code == 200
    body = r.json()
    assert body["original_text"] == REQ and body["brief"] and body["questions"]
    assert c.post("/analyze", json={"text": "hi"}).status_code == 422
    assert c.post("/analyze", json={"text": "x" * 5000}).status_code == 422


def test_pages_stated_inside_a_confirmed_quote_are_not_reported_missing():
    text = "I need a 5-page website for my bakery with a contact form."
    llm = fake_llm([Item(label="Confirmed", category="deliverable", statement="A bakery website.",
                         quote="5-page website for my bakery with a contact form")])
    r = run(analyze(text, llm))
    assert not any(i.category == "scope" and i.label == "Missing" for i in r.items)


def test_one_page_is_not_reported_as_missing_scope():
    text = "I need a simple one-page website with a blog and login."
    llm = fake_llm([Item(label="Confirmed", category="deliverable", statement="A one-page website.",
                         quote="simple one-page website")])
    r = run(analyze(text, llm))
    assert not any(i.category == "scope" and i.label == "Missing" for i in r.items)


def test_non_project_text_is_rejected():
    async def f(text):
        return LLMOutput(is_project_request=False, items=[])
    r = run(analyze("What is the weather today in Pune and what should I wear?", f))
    assert r.items == [] and r.questions == [] and any("project request" in w for w in r.warnings)
    assert all(b.status == "to_be_confirmed" for b in r.brief)

def test_vague_word_in_a_confirmed_item_is_downgraded():
    text = "I need a 3-page website for my gym. It should look clean. I will provide the logo."
    llm = fake_llm([
        Item(label="Confirmed", category="deliverable", statement="A website.", quote="3-page website for my gym"),
        Item(label="Confirmed", category="style", statement="The style should be clean.", quote="It should look clean"),
    ])
    r = run(analyze(text, llm))
    style = next(i for i in r.items if i.category == "style" and "clean" in (i.quote or ""))
    assert style.label == "Unclear" and style.downgraded
    assert next(b for b in r.brief if b.key == "style").value == "To be confirmed"
    assert not any("could not be found" in w for w in r.warnings)


def test_vague_word_inside_a_deliverable_is_not_downgraded():
    llm = fake_llm([Item(label="Confirmed", category="deliverable", statement="A website.", quote="Build a modern website")])
    r = run(analyze(REQ, llm))
    assert next(b for b in r.brief if b.key == "deliverable").status == "confirmed"


def test_rate_limit_gives_a_clear_warning():
    async def limited(text):
        raise LLMError("HTTP 429", "rate_limit")
    r = run(analyze(REQ, limited))
    assert r.mode == "rules_only" and any("rate limit" in w for w in r.warnings)