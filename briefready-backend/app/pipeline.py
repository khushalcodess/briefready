"""Orchestrates: LLM -> verifier -> rule layer -> brief, checklist and questions."""
from typing import Awaitable, Callable, Optional
from .schemas import AnalyzeResponse, Item, LLMOutput, Summary
from .llm import LLMError
from .rules import MISSING_STATEMENT, QUESTION_TEMPLATE, find_vague_terms, mentions
from .verifier import verify_items
from .brief import build_brief, build_checklist, build_questions

LLMFn = Callable[[str], Awaitable[LLMOutput]]
GUARD_CATEGORIES = {"style", "deadline", "budget", "scope", "feature", "constraint", "done_criteria"}


def _guard_vague_confirmed(items: list[Item], vague) -> None:
    """A vague word can never be a confirmed fact: if a Confirmed quote contains one, downgrade it to Unclear."""
    for i in items:
        if i.label != "Confirmed" or not i.verified or i.category not in GUARD_CATEGORIES:
            continue
        v = next((v for v in vague if i.start is not None and not (i.end <= v.start or i.start >= v.end)), None)
        if v:
            i.label = "Unclear"
            i.downgraded = True
            i.reason = f'{i.reason} Contains the vague term "{v.term}", so it is not treated as confirmed.'.strip()


DECISIONS = ["deliverable", "scope", "feature", "style", "content", "deadline", "budget", "done_criteria"]


def _rules_only_items(text: str, vague) -> list[Item]:
    items = []
    for m in mentions(text, "deliverable"):
        items.append(Item(label="Confirmed", category="deliverable", source="rules",
                          statement=f'The request mentions: "{m.group(0)}".', quote=m.group(0),
                          reason="A deliverable keyword appears in the request."))
    for v in vague:
        items.append(Item(label="Unclear", category=v.category, source="rules",
                          statement=f'"{v.term}" is not specific enough.', quote=v.term,
                          reason=v.why, question=v.question))
    return items


def _stated_inside_a_fact(items: list[Item], m) -> bool:
    """True when a verified Confirmed quote already contains this phrase (so it is not 'missing')."""
    return any(i.label == "Confirmed" and i.verified and i.start is not None
               and i.start <= m.start() and m.end() <= i.end for i in items)


def _add_decision_coverage(text: str, items: list[Item]) -> list[Item]:
    """Every important decision must appear: if nothing covers it, add Missing (or Unclear if only touched on)."""
    extra = []
    for cat in DECISIONS:
        if any(i.category == cat for i in items):
            continue
        if any(_stated_inside_a_fact(items, m) for m in mentions(text, cat, limit=10)):
            continue
        ms = mentions(text, cat, limit=1)
        if ms:
            q = ms[0].group(0)
            extra.append(Item(label="Unclear", category=cat, source="rules", statement=f'The request touches on this ("{q}") but states no clear decision.',
                              quote=q, reason="Mentioned but not clearly defined.",
                              question=f'You mentioned "{q}". {QUESTION_TEMPLATE[cat]}'))
        else:
            extra.append(Item(label="Missing", category=cat, source="rules", statement=MISSING_STATEMENT[cat],
                              reason="Not stated in the request."))
    verify_items(text, extra)
    return items + extra


def _not_a_project(text: str, vague) -> AnalyzeResponse:
    return AnalyzeResponse(
        original_text=text, mode="ai", items=[], vague_terms=vague,
        brief=build_brief([]), checklist=build_checklist([]), questions=[],
        summary=Summary(confirmed=0, unclear=0, missing=0),
        warnings=["This does not look like a project request (something to be built, designed, written or fixed). "
                  "Paste a client's request, for example for a website, app, logo or poster."])


async def analyze(text: str, llm_fn: Optional[LLMFn] = None) -> AnalyzeResponse:
    text = text.replace("\r\n", "\n").strip()
    vague = find_vague_terms(text)
    warnings: list[str] = []
    mode = "rules_only"
    items: list[Item] = []

    if llm_fn is not None:
        try:
            out = await llm_fn(text)
            if not out.is_project_request:
                return _not_a_project(text, vague)
            items = [i.model_copy(update={"source": "ai"}) for i in out.items]
            mode = "ai"
        except LLMError as e:
            if e.kind == "rate_limit":
                warnings.append("The AI service is busy (rate limit reached), so this is a rule-based review. "
                                "Please wait a minute and try again for the full AI review.")
            else:
                warnings.append("The AI service is unavailable right now, so this is a rule-based review. "
                                "It finds vague words and missing decisions but extracts fewer details.")
    else:
        warnings.append("AI is not configured, so this is a rule-based review.")

    if mode == "rules_only":
        items = _rules_only_items(text, vague)
        if not mentions(text, "deliverable", limit=1) and not vague:
            warnings.append("No deliverable (website, app, logo...) was found. Is this a project request?")

    items = verify_items(text, items)
    _guard_vague_confirmed(items, vague)
    items = _add_decision_coverage(text, items)

    # drop duplicates (same category and quote)
    seen, unique = set(), []
    for i in items:
        k = (i.category, (i.quote or i.statement).lower(), i.label)
        if k not in seen:
            seen.add(k)
            unique.append(i)
    for n, i in enumerate(unique, 1):
        i.id = f"i{n}"

    if any(i.downgraded and not i.verified for i in unique):
        warnings.append("Some AI points had quotes that could not be found in your request. They were downgraded to Unclear and left out of the brief.")

    summary = Summary(confirmed=sum(i.label == "Confirmed" for i in unique),
                      unclear=sum(i.label == "Unclear" for i in unique),
                      missing=sum(i.label == "Missing" for i in unique))
    return AnalyzeResponse(original_text=text, mode=mode, items=unique, vague_terms=vague,
                           brief=build_brief(unique), checklist=build_checklist(unique),
                           questions=build_questions(unique, vague), summary=summary, warnings=warnings)
    