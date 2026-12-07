# BriefReady

BriefReady turns one vague client request into a reviewed, editable project brief.
It separates **Confirmed**, **Unclear** and **Missing** points, quotes the client's
exact words, and never presents an assumption as a fact.

Built for CodeCrafters India 2026 National Hackathon (Team SoloCoder, solo participant: Khushal Jagdish Patil).

- Live app: https://briefready-sooty.vercel.app
- Backend API: https://briefready-api-vbd7.onrender.com

## What it does

- Paste one project request and get a review beside the original text.
- Every point is labelled Confirmed, Unclear or Missing.
- Confirmed and Unclear points carry a quote from the request. The quote is checked against the original text. If it is not found, the point is moved to Unclear.
- Vague words ("modern", "ASAP", "better") are flagged with a question to ask.
- A readiness panel shows which key decisions are confirmed, unclear or missing.
- The review list can be filtered by label (All, Confirmed, Unclear, Missing).
- The draft brief and checklist use only verified Confirmed details. Everything else says "To be confirmed".
- Prioritised client questions can be copied one by one or all at once.
- Brief sections are editable and the full brief can be copied.
- Light and dark mode.

## Repository structure

    briefready-backend/    Python FastAPI API (LLM adapter, verifier, rules, brief builder)
    briefready-frontend/   React + Vite web app

## How it works

1. The frontend sends the request text to `POST /analyze`.
2. The backend asks an LLM for structured JSON (points, labels, quotes).
3. The verifier searches each quote in the original text (ignoring case, spacing and curly quotes). Confirmed points without an exact match are downgraded to Unclear.
4. A rules layer adds Missing points for key decisions nobody mentioned and flags vague words.
5. The brief builder fills sections only from verified Confirmed points.
6. If the LLM is unavailable, the app falls back to a basic rules-only mode and shows a warning.

## Tech stack

- Frontend: React, Vite, plain CSS
- Backend: Python 3.12, FastAPI, Pydantic v2, httpx, pytest
- LLM: any OpenAI-compatible chat API, configured by environment variables (currently Groq)
- Hosting: Vercel (frontend), Render (backend)

## Run locally

Backend:

    cd briefready-backend
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements-dev.txt
    copy .env.example .env      (then fill in your own values)
    pytest
    uvicorn app.main:app --reload

Frontend:

    cd briefready-frontend
    npm install
    copy .env.example .env      (set VITE_API_URL to your backend URL)
    npm run dev

## Environment variables

Backend (`briefready-backend/.env`, see `.env.example`):

    LLM_API_KEY         API key of the LLM provider (never commit this)
    LLM_BASE_URL        OpenAI-compatible base URL (currently Groq)
    LLM_MODEL           Model name
    ALLOWED_ORIGINS     Allowed frontend URLs, comma separated
    RATE_LIMIT_PER_MIN  Requests per minute per IP (default 10)

Frontend (`briefready-frontend/.env`):

    VITE_API_URL        Backend URL, no trailing slash

## API

- `GET /health` : service status and whether the LLM is configured
- `GET /examples` : sample vague requests
- `POST /analyze` : body `{"text": "..."}` (10 to 4000 characters). Returns items, vague terms, brief, checklist, questions, summary and warnings.

## Testing

Backend unit tests: `pytest` (rules, verifier and pipeline, using a fake LLM).

Manual test on the live site with 8 sample requests (written by the author, not real client messages). Mode was AI in the checks.

| # | Request | Confirmed | Unclear | Missing |
|---|---|---|---|---|
| 1 | Build a modern website quickly | 1 | 2 | 5 |
| 2 | Need a simple app for my shop ASAP | 1 | 2 | 5 |
| 3 | Make my college fest poster look premium | 1 | 1 | 6 |
| 4 | I want an e-commerce site like Amazon but cheaper | 1 | 2 | 6 |
| 5 | Design a logo that feels fresh and trendy | 1 | 1 | 6 |
| 6 | Create a portfolio site, you know what I like | 1 | 1 | 6 |
| 7 | Need a chatbot for my business by next week | 1 | 1 | 6 |
| 8 | Make the website better and more user friendly | 1 | 2 | 5 |

Observed: every Confirmed point had a quote found in the original text, vague or relative time words ("quickly", "ASAP", "by next week") were never marked Confirmed, and the brief