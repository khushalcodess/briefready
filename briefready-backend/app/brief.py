"""Builds the brief, checklist and client questions. Only verified Confirmed items become facts."""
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
    out = [ChecklistItem(text=i.statement, status="confirmed", quote=i.quote)
           for i in items if i.category in ("deliverable", "feature", "scope") and _is_fact(i)]
    for key in CHECKLIST_REQUIRED:
        if not any(i.category == key and _is_fact(i) for i in items):
            out.append(ChecklistItem(text=f"{TITLE[key]}: {TBC}", status="to_be_confirmed"))
    return out


def _overlap(i: Item, v: VagueTerm) -> bool:
    return i.start is not None and i.end is not None and not (i.end <= v.start or i.start >= v.end)


def build_questions(items: list[Item], vague: list[VagueTerm], limit: int = 8) -> list[Question]:
    raw: list[tuple[int, Question]] = []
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
        raw.append((PRIORITY_RANK[i.category], Question(priority="Low", category=i.category, question=q, quote=i.quote)))
    for v in vague:
        if not any(_overlap(i, v) for i in items):
            raw.append((PRIORITY_RANK[v.category], Question(priority="Low", category=v.category,
                                                            question=v.question, quote=v.term)))
    raw.sort(key=lambda t: t[0])
    seen, out = set(), []
    for rank, q in raw:
        k = q.question.lower()
        if k in seen:
            continue
        seen.add(k)
        q.priority = "High" if rank <= 1 else "Medium" if rank <= 3 else "Low"
        out.append(q)
    return out[:limit]
