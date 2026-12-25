import json
from collections import Counter
from ..models import AcademicResource, ResourceAnalysis
from ..services.documents import extract_topics, extract_study_signals
from .llm import generate_text

def _ai_document_insight(row) -> dict:
    """Optional LLM enrichment. Output is descriptive; extracted evidence still comes from the file."""
    prompt = f"""You are CampusMind's Resource Intelligence Agent.
Analyze this academic document excerpt. Return valid JSON only with keys:
document_purpose (short string), key_concepts (array of up to 8 strings),
study_guidance (array of up to 4 short strings).
Do not invent questions, formulas, syllabus units, exam predictions, or facts.
Only identify concepts clearly present in the excerpt.
Filename: {row.filename}
Declared resource type: {row.resource_type}
Excerpt:
{row.extracted_text[:10000]}
"""
    raw = generate_text(prompt).strip()
    raw = raw.removeprefix("```json").removesuffix("```").strip()
    raw = raw.removeprefix("```").removesuffix("```").strip()
    parsed = json.loads(raw)
    concepts = parsed.get("key_concepts", [])
    guidance = parsed.get("study_guidance", [])
    if not isinstance(concepts, list):
        concepts = []
    if not isinstance(guidance, list):
        guidance = []
    return {
        "document_purpose": str(parsed.get("document_purpose", ""))[:500],
        "key_concepts": [str(x)[:120] for x in concepts[:8]],
        "study_guidance": [str(x)[:240] for x in guidance[:4]]
    }


def analyze_resources(db, student_key: str, subject: str = "") -> dict:
    query = db.query(AcademicResource).filter(AcademicResource.owner_key == student_key)
    if subject:
        query = query.filter(AcademicResource.subject == subject)
    rows = query.order_by(AcademicResource.created_at.desc()).all()

    topic_counts = Counter()
    type_counts = Counter()
    resource_summaries = []
    tutorial_questions, assignment_tasks, pyq_topics, formulas = [], [], [], []
    ai_insights = []
    for row in rows:
        topics = json.loads(row.topics_json or "[]") or extract_topics(row.extracted_text)
        signals = extract_study_signals([{"locator": "document", "text": row.extracted_text}])
        kind = (row.resource_type or "notes").lower().replace(" ", "_")
        type_counts[kind] += 1
        topic_counts.update(set(topics))

        if any(token in kind for token in ("tutorial", "worksheet", "question")):
            tutorial_questions.extend({"question": q, "resource_id": row.id, "filename": row.filename}
                                      for q in signals["questions"])
        if "assignment" in kind:
            assignment_tasks.extend({"task": q, "resource_id": row.id, "filename": row.filename}
                                    for q in signals["questions"])
        if any(token in kind for token in ("pyq", "previous", "past_paper", "question_paper")):
            pyq_topics.extend({"topic": topic, "resource_id": row.id, "filename": row.filename}
                              for topic in topics[:12])
        formulas.extend({"formula": formula, "resource_id": row.id, "filename": row.filename}
                        for formula in signals["formulas"])

        summary = {
            "resource_id": row.id, "filename": row.filename, "subject": row.subject,
            "resource_type": row.resource_type, "topics": topics,
            "question_count_detected": len(signals["questions"]),
            "formula_count_detected": len(signals["formulas"]),
            "excerpt": row.extracted_text[:300]
        }
        try:
            cached = db.query(ResourceAnalysis).filter_by(resource_id=row.id).first()
            if cached:
                insight = json.loads(cached.analysis_json)
            else:
                insight = _ai_document_insight(row)
                db.add(ResourceAnalysis(resource_id=row.id, analysis_json=json.dumps(insight)))
                db.commit()
            summary["ai_insight"] = insight
            ai_insights.append({"resource_id": row.id, "filename": row.filename, **insight})
        except (RuntimeError, ValueError, TypeError, KeyError):
            summary["ai_insight"] = None
        resource_summaries.append(summary)

    ranked = sorted(topic_counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return {
        "agent": "Resource Intelligence Agent",
        "resource_count": len(rows),
        "resource_type_counts": dict(type_counts),
        "recurring_topics": [{"topic": topic, "resource_count": count} for topic, count in ranked[:20]],
         "tutorial_questions": tutorial_questions[:100],
        "assignment_tasks": assignment_tasks[:100],
        "pyq_topics": pyq_topics[:100],
        "formulas": formulas[:80],
        "ai_insights": ai_insights,
        "ai_enrichment_enabled": bool(ai_insights),
        "resources": resource_summaries,
        "limitations": [
            "Question and formula extraction uses structural text heuristics and may need manual review.",
            "Topic recurrence is a retrieval signal, not a verified syllabus mapping."
        ]
    }
