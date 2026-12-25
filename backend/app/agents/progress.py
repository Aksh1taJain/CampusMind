from sqlalchemy import func
from ..models import ProgressEvent, StudySession


def summarize_progress(db, student_key: str, subject: str = "") -> dict:
    events_q = db.query(ProgressEvent).filter(ProgressEvent.student_key == student_key)
    sessions_q = db.query(StudySession).filter(StudySession.student_key == student_key)
    if subject:
        events_q = events_q.filter(ProgressEvent.subject == subject)
        sessions_q = sessions_q.filter(StudySession.subject == subject)
    events = events_q.order_by(ProgressEvent.created_at.desc()).limit(200).all()
    sessions = sessions_q.all()

    completed_sessions = [s for s in sessions if s.status == "completed"]
    planned_sessions = [s for s in sessions if s.status in {"planned", "in_progress"}]
    scored = [e.score_percent for e in events if e.score_percent is not None]
    topic_stats = {}
    for event in events:
        if event.topic:
            stats = topic_stats.setdefault(event.topic, {"events": 0, "scores": []})
            stats["events"] += 1
            if event.score_percent is not None:
                stats["scores"].append(event.score_percent)
    topics = []
    for topic, stats in topic_stats.items():
        average = round(sum(stats["scores"]) / len(stats["scores"])) if stats["scores"] else None
        topics.append({"topic": topic, "activity_count": stats["events"], "average_score": average,
                       "needs_revision": average is not None and average < 60})
    return {
        "agent": "Learning Progress Agent",
        "subject": subject or "all subjects",
        "completed_sessions": len(completed_sessions),
        "upcoming_or_active_sessions": len(planned_sessions),
        "minutes_studied": sum(e.duration_minutes for e in events),
        "average_assessment_score": round(sum(scored) / len(scored), 1) if scored else None,
        "topics": topics,
        "recent_activity": [{
            "subject": e.subject, "topic": e.topic, "event_type": e.event_type,
            "score_percent": e.score_percent, "duration_minutes": e.duration_minutes,
            "created_at": e.created_at.isoformat()
        } for e in events[:10]],
        "note": "Progress is calculated from recorded sessions and assessment events; missing activity is not treated as lack of knowledge."
    }
