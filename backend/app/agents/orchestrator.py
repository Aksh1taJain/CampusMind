import json
from datetime import date, datetime, timedelta
from .resource_intelligence import analyze_resources
from .planning import generate_plan
from .learning import answer_from_resources
from .peer_knowledge import retrieve_peer_knowledge
from .progress import summarize_progress
from ..models import AcademicResource, StudySession, ResourceChunk, StudentProfile


def run_orchestrator(db, payload: dict) -> dict:
    student_key = payload["student_key"]
    subject = payload["subject"]

    profile_row = db.query(StudentProfile).filter_by(student_key=student_key).first()
    profile = json.loads(profile_row.profile_json) if profile_row and profile_row.profile_json else {}
    profile_subject = next(
        (item for item in profile.get("subjects", [])
         if item.get("name", "").strip().lower() == subject.strip().lower()),
        {}
    )
    exam_date = payload.get("exam_date") or profile_subject.get("exam_date")
    if isinstance(exam_date, str):
        exam_date = date.fromisoformat(exam_date)
    if exam_date is None:
        raise ValueError(f"No exam date found for {subject}. Add it to the student profile or provide it in the request.")
    available_minutes = payload.get("available_minutes") or profile.get("daily_study_minutes") or 180
    preferred_start = payload.get("preferred_start") or profile.get("preferred_start") or "09:00"
    preferred_end = payload.get("preferred_end") or profile.get("preferred_end") or "21:00"

    resource_result = analyze_resources(db, student_key, subject)

    # Enrich planning inputs with topics extracted from the student's actual uploaded resources.
    extracted_topics = [item["topic"] for item in resource_result["recurring_topics"]]
    ai_concepts = [
        concept
        for insight in resource_result.get("ai_insights", [])
        for concept in insight.get("key_concepts", [])
    ]
    combined_topics = list(dict.fromkeys(ai_concepts + extracted_topics))
    # Prefer explicit student-provided inputs, then enrich from classified uploaded resources.
    planning_input = {
        "subject": subject,
        "exam_date": exam_date,
        "available_minutes": available_minutes,
        "proficiency": payload["proficiency"],
        "weak_topics": payload["weak_topics"],
        "syllabus_topics": payload["syllabus_topics"] or combined_topics,
        "tutorial_questions": payload["tutorial_questions"] or resource_result["tutorial_questions"],
        "assignment_tasks": payload.get("assignment_tasks", []) or resource_result["assignment_tasks"],
        "pyq_topics": payload["pyq_topics"] or resource_result["pyq_topics"],
        "formulas": payload["formulas"] or resource_result["formulas"],
        "mode": payload["mode"]
    }
    planning_result = generate_plan(planning_input)

    learning_result = {
        "agent": "Adaptive Learning Agent",
        "status": "not_requested",
        "message": "Provide a question to run the resource-grounded tutor."
    }
    if payload.get("question"):
        query = db.query(AcademicResource).filter(
            AcademicResource.owner_key == student_key,
            AcademicResource.subject == subject
        )
        rows = query.order_by(AcademicResource.created_at.desc()).limit(12).all()
        row_by_id = {row.id: row for row in rows}
        chunks = db.query(ResourceChunk).filter(
            ResourceChunk.owner_key == student_key,
            ResourceChunk.resource_id.in_(list(row_by_id))
        ).all() if rows else []
        if chunks:
            resource_context = [{
                "resource_id": chunk.resource_id,
                "filename": row_by_id[chunk.resource_id].filename,
                "locator": chunk.locator,
                "content": chunk.content,
                "embedding": json.loads(chunk.embedding_json) if chunk.embedding_json else None
            } for chunk in chunks]
        else:
            resource_context = [{
                "resource_id": row.id, "filename": row.filename,
                "locator": "document", "content": row.extracted_text
            } for row in rows]
        try:
            learning_result = answer_from_resources(payload["question"], resource_context, "quick_revision" if planning_result["mode"] == "exam_proximity" else "detailed")
            learning_result["status"] = "completed"
        except (RuntimeError, ValueError) as exc:
            learning_result = {"agent": "Adaptive Learning Agent", "status": "unavailable", "message": str(exc), "sources": []}

    peer_result = retrieve_peer_knowledge(
        db, payload.get("college", ""), payload.get("department", ""),
        payload.get("semester", ""), subject
    )
    # Persist the plan so the schedule survives restarts and can be updated by the student.
    today = date.today().isoformat()
    db.query(StudySession).filter(
        StudySession.student_key == student_key,
        StudySession.subject == subject,
        StudySession.scheduled_date >= today,
        StudySession.source_agent == "Academic Planning Agent",
        StudySession.status == "planned"
    ).delete(synchronize_session=False)
    now = datetime.now()
    proposed_start = now.replace(minute=0, second=0, microsecond=0)
    if proposed_start <= now:
        proposed_start += timedelta(hours=1)
    preferred_start_time = datetime.strptime(preferred_start, "%H:%M").time()
    preferred_end_time = datetime.strptime(preferred_end, "%H:%M").time()
    preferred_start_dt = datetime.combine(date.today(), preferred_start_time)
    start_at = max(proposed_start, preferred_start_dt)
    if start_at.time() >= preferred_end_time:
        start_at = datetime.combine(date.today() + timedelta(days=1), preferred_start_time)
    persisted_sessions = []
    for task in planning_result["tasks"]:
        task_duration = max(5, task["duration_minutes"])
        day_end = datetime.combine(start_at.date(), preferred_end_time)
        if start_at + timedelta(minutes=task_duration) > day_end:
            start_at = datetime.combine(start_at.date() + timedelta(days=1), preferred_start_time)
        session = StudySession(
            student_key=student_key,
            subject=subject,
            title=task["title"],
            session_type="exam_revision" if planning_result["mode"] == "exam_proximity" else "study",
            scheduled_date=start_at.date().isoformat(),
            start_time=start_at.strftime("%H:%M"),
            duration_minutes=task_duration,
            status="planned",
            priority=task.get("priority", "medium"),
            source_agent="Academic Planning Agent",
            source_refs_json=json.dumps(task.get("source_refs", []))
        )
        db.add(session)
        db.flush()
        persisted_sessions.append({
            "id": session.id,
            "title": session.title,
            "scheduled_date": session.scheduled_date,
            "start_time": session.start_time,
            "duration_minutes": session.duration_minutes,
            "status": session.status,
            "source_refs": task.get("source_refs", [])
        })
        start_at += timedelta(minutes=session.duration_minutes + 10)
    db.commit()
    progress_result = summarize_progress(db, student_key, subject)

    return {
        "orchestrator": "CampusMind Multi-Agent Orchestrator",
        "generated_at": date.today().isoformat(),
        "student_key": student_key,
        "subject": subject,
        "execution_order": [
            "Resource Intelligence Agent",
            "Academic Planning Agent",
            "Adaptive Learning Agent",
            "Peer Knowledge Agent",
            "Learning Progress Agent"
        ],
        "handoffs": {
            "resource_to_planning": {
                "tutorial_questions_used": len(planning_input["tutorial_questions"]),
                "assignment_tasks_used": len(planning_input["assignment_tasks"]),
                "pyq_records_used": len(planning_input["pyq_topics"]),
                "formulas_used": len(planning_input["formulas"]),
                "topics_used": len(planning_input["syllabus_topics"])
            },
            "planning_to_learning": {
                "mode": planning_result["mode"],
                "response_style": "quick_revision" if planning_result["mode"] == "exam_proximity" else "detailed"
            }
        },
        "agents": {
            "resource_intelligence": resource_result,
            "academic_planning": planning_result,
            "adaptive_learning": learning_result,
            "peer_knowledge": peer_result,
            "learning_progress": progress_result
        },
        "persisted_schedule": persisted_sessions,
        "summary": {
            "resources_found": resource_result["resource_count"],
            "planning_mode": planning_result["mode"],
            "available_minutes_used": available_minutes,
            "study_window": {"start": preferred_start, "end": preferred_end},
            "study_tasks_suggested": len(planning_result["tasks"]),
            "tutor_ran": learning_result.get("status") == "completed",
            "peer_posts_found": len(peer_result["posts"]),
            "completed_sessions": progress_result["completed_sessions"]
        }
    }
