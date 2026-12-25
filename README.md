# CampusMind

CampusMind is an AI-assisted academic learning workspace for college students. This package contains the Huddle-inspired React frontend and FastAPI backend in one repository.

## What's updated in this build

- **Plan revision chat:** students can describe schedule changes in natural language. The Academic Planning Agent proposes and saves a revised upcoming schedule; completed sessions are preserved.
- **Custom subject names:** resource upload accepts a subject typed by the student instead of limiting them to three preset subjects.
- **Working community composer:** students can create and publish discussions; posts are saved by the backend and reloaded in the community feed.
- **Distinct preparation modes:** long-term focuses on foundations, worked examples and spaced recall; regular balances syllabus review, practice and active recall; exam proximity prioritises tutorials, PYQs and essential formulas. The fallback plans also differ when no course resources are available.
- **Lecture notes mini-lessons:** uploading a resource under the Lecture notes category automatically asks the Adaptive Learning Agent to explain it as a structured mini-lesson. Students can also click **Explain notes** again from the Resource Library. The existing question-based AI Tutor remains available.

## Requirements

- Node.js 18+
- Python 3.10+
- A Gemini API key for AI-powered explanations, tutoring and plan revision.

## 1. Configure the backend

Open a terminal in `backend`:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env` and add your own Gemini API key:

```env
GEMINI_API_KEY=your_actual_key
GEMINI_MODEL=gemini-2.5-flash
```

Keep `.env` private. Never commit your real API key.

Start the API:

```powershell
uvicorn app.main:app --reload --port 8000
```

The SQLite database is created automatically. Uploaded files are stored in the backend upload directory.

## 2. Start the frontend

Open another terminal in `frontend`:

```powershell
npm install
npm run dev
```

Open the local URL printed by Vite, normally `http://localhost:5173`.

The Vite development server proxies `/api` and `/health` to `http://127.0.0.1:8000`.

## Supported uploads

PDF, PPTX, TXT and Markdown files. Scanned PDFs need OCR/Tesseract support configured on the machine. The backend currently processes selectable text from documents.

## Important prototype boundaries

- The local browser student key is a demo identifier, not production authentication or access control.
- Community discussions are community contributions, not official or verified college notices.
- AI-generated explanations and revised schedules should be reviewed by the student. The system must not treat PYQs as guaranteed exam predictions.
- A production deployment needs authentication, authorization, upload malware checks, rate limits, privacy controls and a production database/storage configuration.
