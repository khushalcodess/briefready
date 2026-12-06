# BriefReady API

Backend for **BriefReady**, a tool that turns one vague project request into a reviewed, editable brief.
It separates **Confirmed**, **Unclear** and **Missing** points, quotes the client's exact words, and never presents an assumption as a fact.

Built for CodeCrafters India 2026 (Team SoloCoder). Frontend repository: _link to be added_.

## How it works
```
request text -> LLM (structured JSON) -> quote verifier -> rule layer -> brief + checklist + client questions
```
1. **LLM** (any OpenAI-compatible API) returns items: label, category, statement, quote, reason, question. Output is validated with Pydantic, with one retry on invalid JSON.
2. **Verifier** (`app/verifier.py`): every quote must appear word for word in the request. A Confirmed item that fails is downgraded to Unclear and removed from the brief.
3. **Rule layer** (`app/rules.py`): a vague-word dictionary ("modern", "ASAP", "premium") and a decision checklist (pages, features, style, content, deadline, budget, definition of done). Any decision nobody covered is added as Missing.
4. **Brief builder** (`app/brief.py`): only verified Confirmed items become facts; everything else says "To be confirmed". Questions are prioritised (scope, features, deadline, style, content, budget).
5. If the LLM is down or not configured, the API still works in **rules-only mode**.

Nothing is stored. Request text is processed in memory and is not logged.

## Run locally
```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env        # then fill LLM_API_KEY (optional: without it, rules-only mode runs)
export $(grep -v '^#' .env | xargs)                    # Windows: set the variables manually
uvicorn app.main:app --reload
```
Open http://localhost:8000/docs to try it. Run tests with `pytest`.

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status and whether AI is configured |
| GET | `/examples` | Sample vague requests for a "Try an example" button |
| POST | `/analyze` | Body `{"text": "..."}` (10 to 4000 characters). Returns items, vague terms, brief, checklist, questions, warnings |

## Deploy (Render)
Create a Web Service from this repo (`render.yaml` is included). Build: `pip install -r requirements.txt`. Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`. Set `LLM_API_KEY`, `LLM_BASE_URL`, `LLM_MODEL` in the dashboard. Never commit keys.

## Tools, libraries and AI disclosure
- Python 3.12, FastAPI, Uvicorn, Pydantic, httpx, pytest.
- LLM provider: _fill in the provider and model you actually use_.
- **AI assistance:** this backend was drafted with the help of an AI assistant (Claude, by Anthropic) and then reviewed, tested and modified by me (Khushal Jagdish Patil). The AI assistant was also used to help write the Round 1 plan.
- No code from earlier projects was reused.

## Known limitations
- Rules-only mode extracts few details; the AI mode is much richer.
- Free LLM tiers can be slow or rate-limited.
- English requests only for now.
