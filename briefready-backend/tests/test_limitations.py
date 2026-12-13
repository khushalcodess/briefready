from app.brief import build_checklist, build_questions, deliverable_kind
from app.rules import QUESTION_TEMPLATE, find_vague_terms
from app.schemas import Item


def mk(label, category, statement, quote=None, question=None):
    return Item(id=f"{category}-{label}", label=label, category=category, statement=statement,
                quote=quote, reason="r", question=question,
                verified=label == "Confirmed", downgraded=False, source="ai", start=None, end=None)


def terms(text):
    return [v.term.lower() for v in find_vague_terms(text)]


def test_and_more_inside_a_phrase_is_not_a_list():
    assert "and more" not in terms("Make the website better and more user friendly")


def test_and_more_at_the_end_is_still_flagged():
    assert "and more" in terms("I need pages, forms and more.")


def test_logo_gets_no_software_feature_question_or_checklist_row():
    items = [mk("Confirmed", "deliverable", "A logo is to be designed.", "Design a logo"),
             mk("Missing", "feature", "The required features are not stated.", None, QUESTION_TEMPLATE["feature"])]
    assert deliverable_kind(items) == "logo"
    assert not any("login" in q.question.lower() for q in build_questions(items, []))
    assert not any(c.text.startswith("Features") for c in build_checklist(items))


def test_website_feature_question_names_the_website():
    items = [mk("Confirmed", "deliverable", "A website is to be built.", "website"),
             mk("Missing", "feature", "The required features are not stated.", None, QUESTION_TEMPLATE["feature"])]
    qs = [q.question for q in build_questions(items, [])]
    assert any("website" in q for q in qs)


def test_chatbot_does_not_get_two_feature_questions():
    items = [mk("Confirmed", "deliverable", "A chatbot is to be built.", "chatbot"),
             mk("Missing", "scope", "The scope of the chatbot is not stated.", None,
                "What functionalities and conversation flows should the chatbot include?"),
             mk("Missing", "feature", "The required features are not stated.", None, QUESTION_TEMPLATE["feature"])]
    qs = [q.question for q in build_questions(items, [])]
    assert sum(1 for q in qs if "functionalit" in q or "features" in q.lower() or "able to do" in q) == 1


def test_mixed_deliverables_keep_the_old_behaviour():
    items = [mk("Confirmed", "deliverable", "A website and a logo are needed.", "website and a logo"),
             mk("Missing", "feature", "The required features are not stated.", None, QUESTION_TEMPLATE["feature"])]
    assert deliverable_kind(items) is None
    assert any(q.question == QUESTION_TEMPLATE["feature"] for q in build_questions(items, []))
    
def test_only_one_feature_style_question():
    items = [mk("Confirmed", "deliverable", "A chatbot is to be built.", "chatbot"),
             mk("Missing", "scope", "The chatbot functions are not stated.", None,
                "What functionalities and platforms should the chatbot support?"),
             mk("Missing", "feature", "The required features are not stated.", None,
                "What specific features do you need?")]
    qs = [q.question for q in build_questions(items, [])]
    assert len([q for q in qs if "functionalit" in q or "feature" in q.lower()]) == 1