"""Rule layer: a predictable second check that does not depend on the LLM.

1. A vague-word dictionary (finds words like "modern", "ASAP", "premium").
2. A decision checklist (finds important decisions the request does not settle).
"""
import re
from typing import Optional 
from .schemas import VagueTerm


def _w(p: str) -> re.Pattern:
    return re.compile(rf"(?<!\w)(?:{p})(?!\w)", re.IGNORECASE)


BRANDS = "amazon|flipkart|uber|facebook|instagram|zomato|swiggy|netflix|airbnb|whatsapp|youtube|tiktok|google|linkedin|twitter"

# (pattern, category, why it is vague, clarifying question with {term})
VAGUE_RULES = [
    (_w(r"modern"), "style", "A style word with no concrete reference.",
     'What does "{term}" look like to you? Please share 2-3 websites or designs you like.'),
    (_w(r"simple|clean|minimal(?:ist)?"), "style", "A style word that can mean very different things.",
     'What do you mean by "{term}"? For example, how many pages or features should it have?'),
    (_w(r"premium|professional|elegant|fresh|trendy|stylish|attractive|beautiful|eye-catching|cool|nice|good[- ]looking|looks? good"),
     "style", "A subjective quality word with no measurable meaning.",
     'You wrote "{term}". Can you share an example of something you consider "{term}"?'),
    (_w(r"user[- ]friendly|intuitive|easy to use"), "style", "Usability is stated as a feeling, not a requirement.",
     'What should "{term}" mean in practice? Who will use it and what must they be able to do easily?'),
    (_w(r"quick(?:ly)?|asap|as soon as possible|soon|urgent(?:ly)?|right away|immediately|fast"), "deadline",
     "A time word with no actual date.",
     'You wrote "{term}". What is the exact date, or how many days do you have in mind?'),
    (_w(r"better|improve(?:d|ments?)?|enhance(?:d)?"), "scope", "No description of what is wrong today or what should change.",
     'You wrote "{term}". What exactly should change, and how will we know it is better?'),
    (_w(r"cheap(?:er)?|low[- ]cost|affordable"), "budget", "No actual amount is given.",
     'You wrote "{term}". What is your budget or price range?'),
    (_w(rf"like (?:{BRANDS})"), "scope", "Comparing to a big product does not say which parts are wanted.",
     'You wrote "{term}". Which specific features of that product do you want?'),
    (_w(r"you know what (?:i|we) (?:like|mean|want)"), "other", "The requirement is assumed to be known.",
     'Please describe what you have in mind, because I cannot assume it.'),
    (_w(r"etc\.?|and so on|and more(?!\s+\w)|something like (?:that|this)"), "scope", "An open-ended list with no stated limit.",
     'You wrote "{term}". What else is included? Please list everything you need.'),
    (_w(r"jaldi(?:\s+se)?|turant|foran"), "deadline", "A Hinglish time word with no actual date.",
     'You wrote "{term}". What is the exact date, or how many days do you have in mind?'),
    (_w(r"a(?:ch|chh|chch)a(?:\s+sa)?|badhiya|sundar|zabardast|mast"), "style", "A Hinglish style word with no concrete reference.",
     'You wrote "{term}". Can you share an example of a design you like?'),
    (_w(r"scalable|robust|secure|powerful|advanced|smart|ai[- ]powered"), "constraint", "A quality word with no measurable target.",
     'You wrote "{term}". What specifically must it do or handle?'),
]


def find_vague_terms(text: str) -> list[VagueTerm]:
    found, seen_terms, taken = [], set(), []
    for pat, cat, why, q in VAGUE_RULES:
        for m in pat.finditer(text):
            span = (m.start(), m.end())
            if any(not (span[1] <= a or span[0] >= b) for a, b in taken):
                continue  # overlaps a term we already found
            key = m.group(0).lower()
            if key in seen_terms:
                continue
            seen_terms.add(key)
            taken.append(span)
            found.append(VagueTerm(term=m.group(0), category=cat, why=why,
                                   question=q.format(term=m.group(0)), start=m.start(), end=m.end()))
    return sorted(found, key=lambda v: v.start)


# ---------- decision checklist ----------
def _p(p: str) -> re.Pattern:
    return re.compile(p, re.IGNORECASE)


NUM = r"(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)"
MONTHS = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"

# What counts as "the request touches on this decision"
MENTION = {
    "deliverable": _p(r"(?<!\w)(?:web ?site|web app(?:lication)?|mobile app|app|logo|poster|landing page|portfolio|e-?commerce(?: site| store)?|chatbot|dashboard|api|brochure|banner|flyer|software|platform|game)(?!\w)"),
    "scope": _p(rf"(?<!\w)(?:{NUM}|single)[\s-](?:static[\s-]|dynamic[\s-])?(?:pages?|screens?|sections?)(?!\w)|(?<!\w)(?:home|about|contact|pricing|services|blog|gallery|shop)\s+page(?!\w)"),
    "feature": _p(r"(?<!\w)(?:log ?in|sign ?up|payments?|checkout|cart|search|booking|admin|chat|notifications?|forms?|upload|filters?|authentication|database)(?!\w)"),
    "style": _p(r"(?<!\w)(?:colou?rs?|fonts?|theme|dark mode|branding|brand guidelines|figma|mock-?ups?|reference sites?)(?!\w)"),
    "content": _p(r"(?<!\w)(?:content|copy|images?|photos?|videos?|i will (?:give|send|provide)|i'll (?:give|send|provide)|you will (?:get|receive) (?:the )?(?:text|images))(?!\w)"),
    "deadline": _p(rf"(?<!\w)(?:deadline|due|by (?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|tomorrow|tonight|next \w+|end of \w+)|within {NUM} (?:days?|weeks?|months?|hours?)|{NUM} (?:days?|weeks?|months?|hours?)|tomorrow|tonight|next (?:week|month)|{MONTHS} \d{{1,2}}|\d{{1,2}}(?:st|nd|rd|th)? {MONTHS}|\d{{1,2}}[/-]\d{{1,2}})(?!\w)"),
    "budget": _p(r"(?:₹|rs\.?|inr|\$|usd|€)\s?\d|(?<!\w)(?:budget|rupees|dollars|i will pay|i can pay|paid)(?!\w)"),
    "done_criteria": _p(r"(?<!\w)(?:done when|complete when|acceptance|sign[- ]off|approved? by|must be able to|should be able to|definition of done|success criteria)(?!\w)"),
}

MISSING_STATEMENT = {
    "deliverable": "What exactly should be delivered is not stated.",
    "scope": "The number and type of pages or screens is not stated.",
    "feature": "The required features are not stated.",
    "style": "No design direction (references, colours, brand) is stated.",
    "content": "Who provides the text, images and logo is not stated.",
    "deadline": "No deadline or date is stated.",
    "budget": "No budget is stated.",
    "done_criteria": "What counts as finished and approved is not stated.",
}

QUESTION_TEMPLATE = {
    "deliverable": "What exactly should be delivered (website, app, design files, source code)?",
    "scope": "How many pages or screens are needed, and what should each one contain?",
    "feature": "Which features must it have (for example login, payments, forms, search)?",
    "style": "Do you have reference websites, brand colours or a logo I should follow?",
    "content": "Who will provide the text, images and logo, and by when?",
    "deadline": "What is the exact deadline, and are there any milestones?",
    "budget": "What is your budget or price range?",
    "done_criteria": "How will we both know the work is finished and approved?",
    "responsibility": "Who is responsible for what (content, hosting, approvals)?",
    "constraint": "Are there technical or other constraints (platform, tools, hosting)?",
    "other": "Is there anything else we should agree before starting?",
}


def mention(text: str, category: str) -> Optional[re.Match]:
    pat = MENTION.get(category)
    return pat.search(text) if pat else None


def mentions(text: str, category: str, limit: int = 3) -> list[re.Match]:
    pat = MENTION.get(category)
    if not pat:
        return []
    out, seen = [], set()
    for m in pat.finditer(text):
        k = m.group(0).lower()
        if k not in seen:
            seen.add(k)
            out.append(m)
        if len(out) >= limit:
            break
    return out
