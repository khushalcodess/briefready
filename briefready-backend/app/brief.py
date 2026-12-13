"""Builds the brief, checklist and client questions. Only verified Confirmed items become facts."""
import re
from .schemas import BriefSection, ChecklistItem, Item, Question, VagueTerm
from .rules import QUESTION_TEMPLATE

SECTIONS = [
    ("deliverable", "Deliverables"), ("feature", "Features"), ("scope", "Pages and scope"),
    ("style", "Design and style"), ("content", "Content (who provides what)"),
    ("deadline", "Deadline"), ("budget", "Budget"), ("responsibility", "Responsibilities"),
    ("done_criteria", "Definition of done"), ("constraint", "Constraints"),
]
TBC = "To be confirmed"
CHECKLIST_REQUIRED = ["deliverable", "feature", "scope", "content", "deadline", "done_criteria"]
TITLE = dict(SECTIONS)

PRIORITY_RANK = {"deliverable": 1, "scope": 1, "feature": 1, "done_criteria": 2, "deadline": 2,
                 "style": 2, "content": 3, "budget": 3, "responsibility": 4, "constraint": 4, "other": 5}

# What kind of thing is being made. Used so that software-style questions are not asked about a poster or logo.
KIND_PATTERNS = {
    "chatbot": r"chat ?bot",
    "poster": r"poster|flyer|banner|brochure",
    "logo": r"logo",
    "website": r"web ?site|landing page|portfolio|e-?commerce",
    "app": r"\bapp\b|application|software|dashboard|platform",
}
DESIGN_KINDS = {"poster", "logo"}  # visual work: "features like login or payments" does not apply

FEATURE_QUESTION = {
    "chatbot": "What should the chatbot be able to do (for example answer FAQs, take orders, hand over to a person)?",
    "website": "Which features must the website have (for example contact form, gallery, login, payments)?",
    "app": "Which features must the app have (for example login, payments, notifications, search)?",
}
FEATURE_WORDS = re.compile(r"feature|functionalit|conversation flow|be able to do", re.IGNORECASE)


def deliverable_kind(items: list[Item]):
    """Return the kind of deliverable, or None if it is unknown or mixed (then nothing is changed)."""
    text = " ".join(f"{i.statement or ''} {i.quote or ''}" for i in items if i.category == "deliverable").lower()
    found = [k for k, pat in KIND_PATTERNS.items() if re.search(pat, text)]
    return found[0] if len(found) == 1 else None


def _is_fact(i: Item) -> bool:
    return i.label == "Confirmed" and i.verified and bool(i.quote)


def build_brief(items: list[Item]) -> list[BriefSection]:
    out = []
    for key, title in SECTIONS:
        facts = [i for i in items if i.category == key and _is_fact(i)]
        if facts:
            out.append(BriefSection(key=key, title=title, value="; ".join(i.statement.rstrip(".") for i in facts) + ".",
                                    status="confirmed", quotes=[i.quote for i in facts]))
        else:
            out.append(BriefSection(key=key, title=title, value=TBC, status="to_be_confirmed"))
    return out


def build_checklist(items: list[Item]) -> list[ChecklistItem]:
    kind = deliverable_kind(items)
    out = [ChecklistItem(text=i.statement, status="confirmed", quote=i.quote)
           for i in items if i.category in ("deliverable", "feature", "scope") and _is_fact(i)]
    for key in CHECKLIST_REQUIRED:
        if key == "feature" and kind in DESIGN_KINDS:
            continue
        if not any(i.category == key and _is_fact(i) for i in items):
            out.append(ChecklistItem(text=f"{TITLE[key]}: {TBC}", status="to_be_confirmed"))
    return out


def _overlap(i: Item, v: VagueTerm) -> bool:
    return i.start is not None and i.end is not None and not (i.end <= v.start or i.start >= v.end)


def build_questions(items: list[Item], vague: list[VagueTerm], limit: int = 8) -> list[Question]:
    kind = deliverable_kind(items)
    raw: list[tuple[int, Question, bool]] = []  # (rank, question, is_generic_feature_template)
    for i in items:
        if i.label == "Confirmed":
            continue
        v = next((v for v in vague if _overlap(i, v)), None)
        if i.question:
            q = i.question
        elif v:
            q = v.question
        elif i.quote:
            q = f'You wrote "{i.quote}". Can you explain exactly what you mean?'
        else:
            q = QUESTION_TEMPLATE.get(i.category, QUESTION_TEMPLATE["other"])

        generic = i.category == "feature" and q == QUESTION_TEMPLATE["feature"]
        if generic:
            if kind in DESIGN_KINDS:
                continue  # no "login, payments" question for a poster or logo
            q = FEATURE_QUESTION.get(kind, q)
        raw.append((PRIORITY_RANK[i.category],
                    Question(priority="Low", category=i.category, question=q, quote=i.quote), generic))
    for v in vague:
        if not any(_overlap(i, v) for i in items):
            raw.append((PRIORITY_RANK[v.category], Question(priority="Low", category=v.category,
                                                            question=v.question, quote=v.term), False))

    # If the AI already asked about features or functions, drop the generic features question
    asked_features = any(FEATURE_WORDS.search(q.question) for _, q, g in raw if not g)
    raw = [t for t in raw if not (t[2] and asked_features)]

    raw.sort(key=lambda t: t[0])
    seen, out, feature_asked = set(), [], False
    for rank, q, _ in raw:
        k = q.question.lower()
        if k in seen:
            continue
        if FEATURE_WORDS.search(q.question):   # keep only one features-style question
            if feature_asked:
                continue
            feature_asked = True
        seen.add(k)
        q.priority = "High" if rank <= 1 else "Medium" if rank <= 3 else "Low"
        out.append(q)
    return out[:limit]