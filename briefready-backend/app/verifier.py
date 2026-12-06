"""Quote verifier: the core guardrail.

Every quote the AI gives must appear word for word in the original request.
A Confirmed item that fails this check is downgraded to Unclear and loses its
quote, so it can never reach the brief.
"""
import re
from typing import Optional
from .schemas import Item

_QUOTE_CHARS = "\"'\u201c\u201d\u2018\u2019` "
_APOS = "'\u2019\u2018"


def _token_regex(tok: str) -> str:
    out = []
    for ch in tok:
        if ch in _APOS:
            out.append(f"[{_APOS}]")
        elif ch in "\"\u201c\u201d":
            out.append("[\"\u201c\u201d]")
        else:
            out.append(re.escape(ch))
    return "".join(out)


def find_quote(original: str, quote: Optional[str]) -> Optional[tuple[int, int]]:
    """Return (start, end) of the quote inside original, ignoring case and whitespace differences."""
    if not quote:
        return None
    q = quote.strip().strip(_QUOTE_CHARS).strip()
    if len(q) < 2:
        return None
    tokens = q.split()
    pattern = r"\s+".join(_token_regex(t) for t in tokens)
    m = re.search(pattern, original, re.IGNORECASE)
    return (m.start(), m.end()) if m else None


def verify_items(original: str, items: list[Item]) -> list[Item]:
    for it in items:
        it.verified = False
        it.downgraded = False
        it.start = it.end = None

        if it.label == "Missing":
            it.quote = None          # Missing means "not in the request", so there is nothing to quote
            it.verified = True
            continue

        span = find_quote(original, it.quote)
        if span:
            it.start, it.end = span
            it.quote = original[span[0]:span[1]]   # always show the client's exact wording
            it.verified = True
            continue

        # The quote is not in the request: never present this as a fact
        if it.label == "Confirmed":
            it.label = "Unclear"
            it.downgraded = True
        it.quote = None
        it.verified = False
        note = "No matching quote was found in the request, so this is not treated as confirmed."
        it.reason = f"{it.reason} {note}".strip()
    return items
