from app.schemas import Item
from app.verifier import find_quote, verify_items

TEXT = "Build a modern website quickly.\nI will send the logo."


def test_exact_quote_found():
    assert find_quote(TEXT, "modern website") is not None


def test_case_and_whitespace_ignored():
    s, e = find_quote(TEXT, "  MODERN   website ")
    assert TEXT[s:e] == "modern website"


def test_quote_across_line_break():
    s, e = find_quote(TEXT, "quickly. I will send")
    assert TEXT[s:e] == "quickly.\nI will send"


def test_invented_quote_not_found():
    assert find_quote(TEXT, "five pages with a blog") is None


def test_confirmed_with_fake_quote_is_downgraded():
    it = Item(label="Confirmed", category="scope", statement="Five pages.", quote="five pages")
    verify_items(TEXT, [it])
    assert it.label == "Unclear" and it.downgraded and it.quote is None and not it.verified


def test_confirmed_without_quote_is_downgraded():
    it = Item(label="Confirmed", category="deliverable", statement="A website.", quote=None)
    verify_items(TEXT, [it])
    assert it.label == "Unclear" and it.downgraded


def test_valid_quote_is_kept_with_original_wording():
    it = Item(label="Confirmed", category="deliverable", statement="A website.", quote="MODERN WEBSITE")
    verify_items(TEXT, [it])
    assert it.label == "Confirmed" and it.verified and it.quote == "modern website"


def test_missing_never_keeps_a_quote():
    it = Item(label="Missing", category="budget", statement="No budget.", quote="anything")
    verify_items(TEXT, [it])
    assert it.quote is None and it.verified
