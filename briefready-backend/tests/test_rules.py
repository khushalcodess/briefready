from app.rules import find_vague_terms, mention


def terms(t):
    return [v.term.lower() for v in find_vague_terms(t)]


def test_finds_modern_and_quickly():
    assert terms("Build a modern website quickly") == ["modern", "quickly"]


def test_finds_asap_and_simple():
    assert terms("Need a simple app for my shop, ASAP.") == ["simple", "asap"]


def test_brand_comparison():
    assert "like amazon" in terms("I want an e-commerce site like Amazon but cheaper")


def test_specific_request_has_no_vague_terms():
    assert terms("A 5-page website with a contact form, due 20 December") == []


def test_deadline_mention():
    assert mention("Please finish by 20 December", "deadline")
    assert not mention("Build a website", "deadline")


def test_budget_mention():
    assert mention("Budget is Rs 15000", "budget")


def test_hyphenated_page_counts_are_detected():
    assert mention("a 5-page website", "scope")
    assert mention("a simple one-page website", "scope")
    assert mention("a single page site", "scope")


def test_hinglish_vague_words():
    assert terms("Mujhe website chahiye, jaldi se, achha sa design ho.") == ["jaldi se", "achha sa"]
