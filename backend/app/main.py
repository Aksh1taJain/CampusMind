import json
from uuid import uuid4
from pathlib import Path
from fastapi import FastAPI, Depends, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_
from sqlalchemy.orm import Session
from .config import settings
from .database import Base, engine, get_db
from .models import AcademicResource, StudentProfile, StudySession, ProgressEvent, PeerKnowledgePost, ResourceChunk
from .schemas import (ProfileInput, PlanningRequest, ChatRequest, AgentRunRequest, StudySessionCreate, StudySessionUpdate, ProgressEventCreate, PeerPostCreate, PlanRevisionRequest, ExplainResourceRequest)
from .services.documents import extract_text, extract_topics, extract_document, split_into_chunks, tokenize
from .services.embeddings import embed_texts, serialize_embedding
from .agents.planning import generate_plan
from .agents.learning import answer_from_resources
from .agents.llm import generate_text
from .agents.orchestrator import run_orchestrator
from .agents.progress import summarize_progress
from .agents.resource_intelligence import analyze_resources

app = FastAPI(title="CampusMind API", version="0.1.0", description="Academic resources and AI learning agents")
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
Base.metadata.create_all(bind=engine)

@app.get("/health")
def health():
    return {"status": "ok", "service": "campusmind-api"}

@app.put("/api/profile")
def save_profile(payload: ProfileInput, db: Session = Depends(get_db)):
    row = db.query(StudentProfile).filter_by(student_key=payload.student_key).first()
    if row is None:
        row = StudentProfile(student_key=payload.student_key)
        db.add(row)
    row.college, row.department, row.semester = payload.college, payload.department, payload.semester
    row.profile_json = json.dumps(payload.model_dump(mode="json"))
    db.commit()
    return {"saved": True, "student_key": row.student_key}

@app.get("/api/profile/{student_key}")
def read_profile(student_key: str, db: Session = Depends(get_db)):
    row = db.query(StudentProfile).filter_by(student_key=student_key).first()
    if not row:
        raise HTTPException(404, "Student profile not found")
    return json.loads(row.profile_json)

@app.post("/api/resources", status_code=201)
async def upload_resource(file: UploadFile = File(...), owner_key: str = Form(...), subject: str = Form(...), resource_type: str = Form("notes"), visibility: str = Form("private"), db: Session = Depends(get_db)):
    if visibility not in {"private", "public"}:
        raise HTTPException(400, "visibility must be private or public")
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in {".pdf", ".pptx", ".ppt", ".txt", ".md"}:
        raise HTTPException(415, "Supported formats: PDF, PPTX, TXT and MD.")
    content = await file.read()
    if len(content) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"File exceeds {settings.max_upload_mb} MB.")
    folder = Path(settings.upload_dir).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    safe_name = Path(file.filename or "resource").name
    stored = folder / f"{uuid4().hex}{suffix}"
    stored.write_bytes(content)
    try:
        source_blocks = extract_document(stored)
        extracted = "\\n\\n".join(f"[{block['locator']}]\\n{block['text']}" for block in source_blocks)
    except Exception as exc:
        stored.unlink(missing_ok=True)
        raise HTTPException(422, f"Document processing failed: {exc}")
    if not extracted.strip():
        stored.unlink(missing_ok=True)
        raise HTTPException(422, "No selectable text was found. Scanned PDFs need OCR before they can be indexed.")
    topics = extract_topics(extracted)
    row = AcademicResource(owner_key=owner_key, filename=safe_name, subject=subject, resource_type=resource_type, visibility=visibility, extracted_text=extracted, topics_json=json.dumps(topics))
    db.add(row)
    db.flush()
    chunks = split_into_chunks(source_blocks)
    vectors = embed_texts([chunk["text"] for chunk in chunks])
    for chunk, vector in zip(chunks, vectors):
        db.add(ResourceChunk(
            resource_id=row.id, owner_key=owner_key, subject=subject,
            locator=chunk["locator"], chunk_index=chunk["chunk_index"],
            content=chunk["text"], token_count=len(tokenize(chunk["text"])),
            embedding_json=serialize_embedding(vector)
        ))
    db.commit()
    db.refresh(row)
    return {"id": row.id, "filename": row.filename, "subject": row.subject,
            "resource_type": row.resource_type, "visibility": row.visibility,
            "topics": topics, "chunk_count": len(chunks),
            "characters_extracted": len(extracted), "excerpt": extracted[:500]}

@app.post("/api/resources/reindex")
def reindex_resources(owner_key: str, subject: str = "", db: Session = Depends(get_db)):
    query = db.query(ResourceChunk).filter(ResourceChunk.owner_key == owner_key)
    if subject:
        query = query.filter(ResourceChunk.subject == subject)
    chunks = query.all()
    pending = [chunk for chunk in chunks if not chunk.embedding_json]
    vectors = embed_texts([chunk.content for chunk in pending])
    indexed = 0
    for chunk, vector in zip(pending, vectors):
        if vector:
            chunk.embedding_json = serialize_embedding(vector)
            indexed += 1
    db.commit()
    return {"chunks_found": len(chunks), "chunks_needing_embeddings": len(pending),
            "embeddings_created": indexed,
            "message": "Embeddings are optional; BM25 retrieval remains available when no API key is configured."}


@app.get("/api/resources")
def list_resources(owner_key: str, include_public: bool = False, db: Session = Depends(get_db)):
    query = db.query(AcademicResource)
    if include_public:
        query = query.filter(or_(AcademicResource.owner_key == owner_key, AcademicResource.visibility == "public"))
    else:
        query = query.filter(AcademicResource.owner_key == owner_key)
    rows = query.order_by(AcademicResource.created_at.desc()).all()
    return [{"id": row.id, "filename": row.filename, "subject": row.subject, "resource_type": row.resource_type, "visibility": row.visibility, "topics": json.loads(row.topics_json), "excerpt": row.extracted_text[:240]} for row in rows]

@app.get("/api/agents/resources/analyze")
def resource_intelligence(student_key: str, subject: str = "", db: Session = Depends(get_db)):
    return analyze_resources(db, student_key, subject)


@app.post("/api/agents/planning/generate")
def planning_agent(payload: PlanningRequest):
    try:
        return generate_plan(payload.model_dump(mode="json"))
    except ValueError as exc:
        raise HTTPException(422, str(exc))

@app.post("/api/agents/learning/ask")
def learning_agent(payload: ChatRequest, db: Session = Depends(get_db)):
    query = db.query(AcademicResource).filter(AcademicResource.owner_key == payload.student_key)
    if payload.resource_ids:
        query = query.filter(AcademicResource.id.in_(payload.resource_ids))
    elif payload.subject:
        query = query.filter(AcademicResource.subject == payload.subject)
    rows = query.all()
    if not rows:
        raise HTTPException(404, "No matching private resources found.")
    resource_ids = [row.id for row in rows]
    chunks = db.query(ResourceChunk).filter(
        ResourceChunk.owner_key == payload.student_key,
        ResourceChunk.resource_id.in_(resource_ids)
    ).all()
    if chunks:
        resources = [{
            "resource_id": chunk.resource_id,
            "filename": next((row.filename for row in rows if row.id == chunk.resource_id), "course-resource"),
            "locator": chunk.locator, "content": chunk.content,
            "embedding": json.loads(chunk.embedding_json) if chunk.embedding_json else None
        } for chunk in chunks]
    else:
        resources = [{
            "resource_id": row.id, "filename": row.filename,
            "locator": "document", "content": row.extracted_text
        } for row in rows]
    try:
        return answer_from_resources(payload.question, resources, payload.mode)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except ValueError as exc:
        raise HTTPException(400, str(exc))


@app.post("/api/orchestrator/run")
def orchestrator_run(payload: AgentRunRequest, db: Session = Depends(get_db)):
    """Coordinate all five agents for one student + subject workflow."""
    try:
        return run_orchestrator(db, payload.model_dump(mode="json"))
    except ValueError as exc:
        raise HTTPException(422, str(exc))


@app.post("/api/study-sessions", status_code=201)
def create_study_session(payload: StudySessionCreate, db: Session = Depends(get_db)):
    row = StudySession(
        student_key=payload.student_key, subject=payload.subject, title=payload.title,
        session_type=payload.session_type, scheduled_date=payload.scheduled_date.isoformat(),
        start_time=payload.start_time, duration_minutes=payload.duration_minutes,
        priority=payload.priority, source_refs_json=json.dumps(payload.source_refs)
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return study_session_to_dict(row)


def study_session_to_dict(row):
    return {
        "id": row.id, "student_key": row.student_key, "subject": row.subject,
        "title": row.title, "session_type": row.session_type,
        "scheduled_date": row.scheduled_date, "start_time": row.start_time,
        "duration_minutes": row.duration_minutes, "status": row.status,
        "priority": row.priority, "source_refs": json.loads(row.source_refs_json or "[]"),
        "created_at": row.created_at.isoformat()
    }


@app.get("/api/study-sessions")
def get_study_sessions(student_key: str, start_date: str | None = None,
                       end_date: str | None = None, subject: str | None = None,
                       db: Session = Depends(get_db)):
    query = db.query(StudySession).filter(StudySession.student_key == student_key)
    if start_date:
        query = query.filter(StudySession.scheduled_date >= start_date)
    if end_date:
        query = query.filter(StudySession.scheduled_date <= end_date)
    if subject:
        query = query.filter(StudySession.subject == subject)
    rows = query.order_by(StudySession.scheduled_date, StudySession.start_time).all()
    return [study_session_to_dict(row) for row in rows]


@app.patch("/api/study-sessions/{session_id}")
def update_study_session(session_id: int, payload: StudySessionUpdate,
                         student_key: str, db: Session = Depends(get_db)):
    row = db.query(StudySession).filter_by(id=session_id, student_key=student_key).first()
    if not row:
        raise HTTPException(404, "Study session not found.")
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        if value is not None:
            setattr(row, field, value.isoformat() if field == "scheduled_date" else value)
    db.commit()
    db.refresh(row)
    if row.status == "completed":
        already_recorded = db.query(ProgressEvent).filter_by(
            student_key=student_key, notes=f"study_session:{row.id}"
        ).first()
        if not already_recorded:
            db.add(ProgressEvent(
                student_key=student_key, subject=row.subject, topic=row.title,
                event_type="session_completed", duration_minutes=row.duration_minutes,
                notes=f"study_session:{row.id}"
            ))
            db.commit()
    return study_session_to_dict(row)


@app.delete("/api/study-sessions/{session_id}")
def delete_study_session(session_id: int, student_key: str, db: Session = Depends(get_db)):
    row = db.query(StudySession).filter_by(id=session_id, student_key=student_key).first()
    if not row:
        raise HTTPException(404, "Study session not found.")
    db.delete(row)
    db.commit()
    return {"deleted": True, "id": session_id}


@app.post("/api/agents/learning/explain")
def explain_uploaded_resource(payload: ExplainResourceRequest, db: Session = Depends(get_db)):
    row = db.query(AcademicResource).filter_by(id=payload.resource_id, owner_key=payload.student_key).first()
    if not row:
        raise HTTPException(404, "The selected resource was not found in your library.")
    if not row.extracted_text.strip():
        raise HTTPException(400, "This resource has no extractable text to explain.")
    prompt = f"""You are CampusMind's lecture-notes teaching assistant. Explain the uploaded lecture material as a clear mini-lesson for a college student. Use only the supplied notes. Structure the response with: 1) a short overview, 2) concepts explained in simple language, 3) important formulas/terms and what they mean, 4) a small worked example only if supported, 5) a quick self-check with three questions. If the notes do not contain enough information for a section, say so. Do not invent facts. Cite the source filename and page/slide markers where available.\nRESOURCE: {row.filename}\nNOTES:\n{row.extracted_text[:24000]}"""
    try:
        explanation = generate_text(prompt)
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    return {"resource_id": row.id, "filename": row.filename, "subject": row.subject, "explanation": explanation, "sources": [{"filename": row.filename, "locator": "uploaded lecture notes"}]}


@app.post("/api/plans/revise")
def revise_study_plan(payload: PlanRevisionRequest, db: Session = Depends(get_db)):
    from datetime import date as date_type, datetime, timedelta
    current = db.query(StudySession).filter(
        StudySession.student_key == payload.student_key, StudySession.subject == payload.subject,
        StudySession.status == "planned", StudySession.scheduled_date >= date_type.today().isoformat()
    ).order_by(StudySession.scheduled_date, StudySession.start_time).all()
    if not current:
        raise HTTPException(404, "There is no upcoming saved plan for this subject. Generate a plan first.")
    schedule = [{"title": x.title, "scheduled_date": x.scheduled_date, "start_time": x.start_time, "duration_minutes": x.duration_minutes, "priority": x.priority} for x in current]
    prompt = f"""You revise a student's existing study schedule. Return ONLY valid JSON with a top-level key `sessions`, an array of objects with title, scheduled_date (YYYY-MM-DD), start_time (HH:MM, 24-hour), duration_minutes (integer 5-240), priority (low/medium/high). Respect the student's change request, preserve useful tasks, avoid scheduling after the exam date, and keep total study time per day within {payload.available_minutes} minutes. Do not invent course content. Existing schedule: {json.dumps(schedule)}. Exam date: {payload.exam_date or 'not supplied'}. Student request: {payload.request}."""
    try:
        raw = generate_text(prompt)
        cleaned = raw.strip().removeprefix("```json").removesuffix("```").strip()
        proposed = json.loads(cleaned).get("sessions", [])
        if not proposed or len(proposed) > 30:
            raise ValueError("The AI returned an invalid schedule.")
        for item in proposed:
            date_type.fromisoformat(item["scheduled_date"])
            datetime.strptime(item["start_time"], "%H:%M")
            item["duration_minutes"] = max(5, min(240, int(item["duration_minutes"])))
            if payload.exam_date and date_type.fromisoformat(item["scheduled_date"]) > payload.exam_date:
                raise ValueError("The revised schedule includes a session after the exam date.")
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"Could not safely apply the AI schedule revision: {exc}")
    for old in current:
        db.delete(old)
    saved = []
    for item in proposed:
        session = StudySession(student_key=payload.student_key, subject=payload.subject, title=str(item["title"])[:255],
            session_type="study", scheduled_date=item["scheduled_date"], start_time=item["start_time"],
            duration_minutes=item["duration_minutes"], status="planned", priority=item.get("priority", "medium"), source_agent="Academic Planning Agent")
        db.add(session); db.flush()
        saved.append({"id": session.id, "title": session.title, "scheduled_date": session.scheduled_date, "start_time": session.start_time, "duration_minutes": session.duration_minutes})
    db.commit()
    return {"message": "Your upcoming study plan has been revised and saved. Completed sessions were left untouched.", "sessions": saved}


@app.post("/api/progress/events", status_code=201)
def record_progress(payload: ProgressEventCreate, db: Session = Depends(get_db)):
    row = ProgressEvent(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "student_key": row.student_key, "subject": row.subject,
            "topic": row.topic, "event_type": row.event_type,
            "score_percent": row.score_percent, "duration_minutes": row.duration_minutes,
            "created_at": row.created_at.isoformat()}


@app.get("/api/progress/summary")
def progress_summary(student_key: str, subject: str = "", db: Session = Depends(get_db)):
    return summarize_progress(db, student_key, subject)


@app.post("/api/community/posts", status_code=201)
def create_peer_post(payload: PeerPostCreate, db: Session = Depends(get_db)):
    row = PeerKnowledgePost(
        college=payload.college, department=payload.department, semester=payload.semester,
        subject=payload.subject, title=payload.title, body=payload.body,
        author_key=payload.author_key, verification_status="community"
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "title": row.title, "verification_status": row.verification_status,
            "message": "Published as a community contribution, not an official or verified college notice."}


@app.get("/api/community/posts")
def get_peer_posts(college: str, department: str = "", semester: str = "",
                   subject: str = "", db: Session = Depends(get_db)):
    from .agents.peer_knowledge import retrieve_peer_knowledge
    return retrieve_peer_knowledge(db, college, department, semester, subject)
