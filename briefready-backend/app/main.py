"""BriefReady API. Request text is processed in memory only: it is never stored or logged."""
import os
import time
from collections import defaultdict, deque
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from .schemas import AnalyzeRequest, AnalyzeResponse
from .pipeline import analyze
from .llm import call_llm, get_settings

app = FastAPI(title="BriefReady API", version="0.1.0",
              description="Turns one vague project request into a reviewed, editable brief.")

origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])

EXAMPLES = [
    "Build a modern website quickly.",
    "Need a simple app for my shop, ASAP.",
    "Make my college fest poster look premium.",
    "I want an e-commerce site like Amazon but cheaper.",
    "Design a logo that feels fresh and trendy.",
    "Create a portfolio site, you know what I like.",
    "Need a chatbot for my business by next week.",
    "Make the website better and more user friendly.",
    "I need a 5-page website for my bakery (Home, Menu, About, Gallery, Contact) with a contact form. "
    "I will send the photos and menu text. Please finish by 20 December. Budget is Rs 15000.",
]

_hits: dict[str, deque] = defaultdict(deque)


def _rate_limit(request: Request) -> None:
    limit = int(os.getenv("RATE_LIMIT_PER_MIN", "10"))
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "unknown")).split(",")[0].strip()
    now, q = time.time(), _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= limit:
        raise HTTPException(status_code=429, detail="Too many requests. Please wait a minute and try again.")
    q.append(now)


def get_llm_fn():
    """Returns the LLM function, or None when no API key is set (rules-only mode)."""
    return call_llm if get_settings() else None


@app.get("/")
def root():
    return {"name": "BriefReady API", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok", "ai_configured": get_settings() is not None}


@app.get("/examples")
def examples():
    return {"examples": EXAMPLES}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_endpoint(body: AnalyzeRequest, request: Request):
    _rate_limit(request)
    if not body.text.strip():
        raise HTTPException(status_code=422, detail="Please paste a project request.")
    return await analyze(body.text, get_llm_fn())

from app.reply import router as reply_router
app.include_router(reply_router)