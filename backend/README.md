# CampusMind Backend — AI Intelligence Prototype

This backend is intentionally built for a local hackathon prototype:
- **FastAPI** for the API.
- **SQLite** for persistent profiles, resources, source chunks, study sessions, progress events and community posts.
- **Gemini** for document insight enrichment, optional embeddings, plan explanations and resource-grounded tutoring.
- No Supabase, no PostgreSQL and no authentication integration in this prototype.

`student_key` is a demo ownership identifier only. Keep the API on localhost and do not use sensitive real student data.

## Five specialised agents

### 1. Resource Intelligence Agent
- Extracts text from PDF, PPTX, TXT and Markdown files.
- Preserves page/slide locations.
- Splits documents into retrievable chunks.
- Extracts likely tutorial/assignment questions, formulas and recurring topics using transparent text heuristics.
- Uses Gemini optionally to produce cached document purpose, key concepts and study guidance.
- Creates Gemini embeddings for chunks when the API key is configured.

### 2. Academic Planning Agent
- Supports long-term, regular and exam-proximity modes.
- Uses exam date, available study minutes, weak topics and resource evidence.
- Near exams, prioritises unfinished tutorials, assignments, PYQs, formulas and weak topics.
- Uses source resource IDs in the generated plan where available.
- Does not claim PYQs predict or guarantee future exam questions.

### 3. Adaptive Learning Agent
- Retrieves relevant source chunks with BM25 ranking.
- Uses hybrid BM25 + Gemini embedding similarity when embeddings are available; otherwise falls back to BM25.
- Sends only the highest-ranked excerpts to Gemini.
- Requires the model to answer from supplied material and cite the exact filename and page/slide locator.
- Supports detailed explanations and concise exam revision.

### 4. Peer Knowledge Agent
- Retrieves actual community posts scoped by college, department, semester and subject.
- Labels posts as community contributions; it does not fabricate college-specific policies or official answers.

### 5. Learning Progress Agent
- Aggregates completed sessions, study time, assessment averages and topic-level revision signals.
- Completing a saved study session creates a progress event once.
- Missing progress data is not interpreted as a lack of knowledge.

## Orchestrator

`POST /api/orchestrator/run` coordinates all five agents in sequence:
1. Resource Intelligence analyses the student's uploaded subject resources.
2. Its extracted tutorial questions, assignment questions, PYQ topics, formulas and concepts are handed to Academic Planning.
3. The plan determines whether the Adaptive Learning Agent uses detailed or quick-revision style. If a question is included, the tutor retrieves relevant source chunks.
4. Peer Knowledge retrieves matching college-specific community posts.
5. Learning Progress summarises the student's saved schedule and recorded learning activity.
6. The orchestrator persists the generated study tasks in SQLite and returns each agent's result plus handoff metadata.

Regenerating a plan replaces only outstanding generated sessions for the same subject; completed sessions are preserved.

## Run locally — Windows PowerShell

```powershell
cd campusmind-backend
python -m venv .venv
.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your `GEMINI_API_KEY` to `.env` to enable Gemini-powered tutoring, document insights and embeddings. The deterministic planner and BM25 retrieval fallback work without a key.

```powershell
uvicorn app.main:app --reload --port 8000
```

- Health check: http://localhost:8000/health
- Interactive API docs: http://localhost:8000/docs

## Main API routes

| Route | Purpose |
|---|---|
| `POST /api/resources` | Upload and index an academic resource |
| `GET /api/resources` | List a student's resources |
| `GET /api/agents/resources/analyze` | Run Resource Intelligence |
| `POST /api/agents/planning/generate` | Generate a study plan |
| `POST /api/agents/learning/ask` | Ask the resource-grounded tutor |
| `POST /api/orchestrator/run` | Coordinate all five agents and save the plan |
| `POST /api/study-sessions` | Create a persistent study session |
| `GET /api/study-sessions` | List sessions, optionally filtered by date and subject |
| `PATCH /api/study-sessions/{id}` | Update session status or details |
| `DELETE /api/study-sessions/{id}` | Delete a session |
| `POST /api/progress/events` | Record a revision or assessment event |
| `GET /api/progress/summary` | Retrieve learning progress |
| `POST /api/community/posts` | Create a community post |
| `GET /api/community/posts` | Retrieve college-scoped posts |

## Example orchestrator request

```json
{
  "student_key": "demo-student",
  "college": "Example College",
  "department": "Computer Science",
  "semester": "8",
  "subject": "Deep Learning for NLP",
  "exam_date": "2027-01-10",
  "available_minutes": 180,
  "proficiency": "intermediate",
  "weak_topics": ["attention mechanisms", "transformers"],
  "mode": "auto",
  "question": "Explain scaled dot-product attention"
}
```

Upload the subject's tutorials, assignments and PYQs first. Set `resource_type` to `tutorial`, `assignment` or `pyq` so Resource Intelligence can route the extracted evidence to the right planner inputs.

## OCR for scanned PDFs

Selectable-text PDFs are processed directly. For scanned PDFs, install the Tesseract OCR application separately and ensure its executable is on PATH. Python packages `pytesseract` and `Pillow` are included in `requirements.txt`.

## Tests

Run the built-in unit tests:

```powershell
python -m unittest discover -s tests -v
```

## Prototype boundaries / next work

- This is not production authentication. `student_key` is not a secure identity credential.
- SQLite is local prototype persistence, not a multi-user production database.
- Resource question/formula detection uses heuristics and should be checked against real course documents.
- Gemini enrichment and embedding calls are optional and depend on API quota/configuration.
- BM25 remains the retrieval fallback when embeddings are unavailable.
- Peer posts are community-supplied and unverified by default.
- OCR quality depends on scan quality and Tesseract language packs.
- Before a public release, add proper identity/authorization, upload scanning, moderation, rate limits, migrations, backup/restore and deployment controls.
