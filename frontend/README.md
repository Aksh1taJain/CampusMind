# CampusMind Huddle Frontend

React + Vite frontend using the existing Huddle-inspired visual design.

## Requirements
- Node.js 18+
- CampusMind FastAPI backend running on `http://127.0.0.1:8000`

## Start the frontend

```powershell
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`).

The included `vite.config.js` proxies `/api/*` and `/health` requests to the FastAPI backend on port 8000. Keep the backend terminal running while using the frontend. No separate CORS configuration is needed for the normal local Vite workflow.

## Connected features
- Backend health/connection indicator.
- SQLite-backed study schedule loading and completion updates.
- Persistent manual study-session creation.
- Academic profile and exam-date persistence.
- Orchestrator execution for the selected subject and preparation mode.
- PDF/PPTX/TXT/Markdown upload with resource category, extraction and indexing.
- Live resource library data from SQLite.
- Adaptive Learning Agent question answering with source references.
- Automatic AI mini-lesson generation after uploading lecture notes, plus an option to explain any resource again.
- Study-plan revision chat: describe schedule changes in natural language and the agent revises upcoming saved sessions.
- Working college community discussion composer connected to the post-creation API.
- Free-text subject entry during resource upload (no fixed subject dropdown).
- Learning progress summary from recorded sessions and assessments.
- College community post retrieval and creation through the discussion composer.

## Local demo identity
The frontend uses a local demo student key stored in browser local storage. This is a prototype identifier, not authentication or secure access control. It can be cleared by removing the `campusmind.studentKey` local-storage entry.

## Notes
- The backend must be running before frontend API features can work.
- Add `GEMINI_API_KEY` to the backend `.env` to enable Gemini-powered tutoring, document insights and embeddings.
- The backend accepts PDF, PPTX, TXT and Markdown. Scanned PDFs additionally need the Tesseract OCR application installed on the computer.
