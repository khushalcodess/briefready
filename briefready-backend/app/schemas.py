"""Pydantic models: the contract between the LLM, the verifier and the frontend."""
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator

Label = Literal["Confirmed", "Unclear", "Missing"]
Category = Literal[
    "deliverable", "feature", "scope", "style", "content", "deadline",
    "budget", "responsibility", "done_criteria", "constraint", "other",
]

_CATEGORY_ALIASES = {
    "date": "deadline", "dates": "deadline", "timeline": "deadline", "time": "deadline",
    "pages": "scope", "page": "scope", "design": "style", "ui": "style", "visual": "style",
    "features": "feature", "deliverables": "deliverable", "requirement": "feature",
    "acceptance": "done_criteria", "done": "done_criteria", "responsibilities": "responsibility",
    "constraints": "constraint", "price": "budget", "cost": "budget",
}


class Item(BaseModel):
    """One reviewed point from the request."""
    model_config = ConfigDict(extra="ignore")

    label: Label
    category: Category = "other"
    statement: str = Field(min_length=1, max_length=400)
    quote: Optional[str] = Field(default=None, max_length=400)
    reason: str = Field(default="", max_length=500)
    question: Optional[str] = Field(default=None, max_length=300)

    # Filled in by our own code, never trusted from the LLM
    id: str = ""
    verified: bool = False       # True when the quote was found word for word in the request
    downgraded: bool = False     # True when the verifier lowered the label
    source: Literal["ai", "rules"] = "ai"
    start: Optional[int] = None  # character span of the quote in the original text
    end: Optional[int] = None

    @field_validator("label", mode="before")
    @classmethod
    def _label(cls, v):
        v = str(v).strip().capitalize()
        return v if v in ("Confirmed", "Unclear", "Missing") else "Unclear"

    @field_validator("category", mode="before")
    @classmethod
    def _category(cls, v):
        v = str(v).strip().lower().replace(" ", "_")
        v = _CATEGORY_ALIASES.get(v, v)
        return v if v in Category.__args__ else "other"


class LLMOutput(BaseModel):
    model_config = ConfigDict(extra="ignore")
    is_project_request: bool = True
    items: list[Item] = Field(default_factory=list, max_length=40)


class VagueTerm(BaseModel):
    term: str
    category: Category
    why: str
    question: str
    start: int
    end: int


class BriefSection(BaseModel):
    key: str
    title: str
    value: str                       # confirmed statements, or "To be confirmed"
    status: Literal["confirmed", "to_be_confirmed"]
    quotes: list[str] = []


class ChecklistItem(BaseModel):
    text: str
    status: Literal["confirmed", "to_be_confirmed"]
    quote: Optional[str] = None


class Question(BaseModel):
    priority: Literal["High", "Medium", "Low"]
    category: Category
    question: str
    quote: Optional[str] = None


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=10, max_length=4000)


class Summary(BaseModel):
    confirmed: int
    unclear: int
    missing: int


class AnalyzeResponse(BaseModel):
    original_text: str
    mode: Literal["ai", "rules_only"]
    items: list[Item]
    vague_terms: list[VagueTerm]
    brief: list[BriefSection]
    checklist: list[ChecklistItem]
    questions: list[Question]
    summary: Summary
    warnings: list[str] = []
