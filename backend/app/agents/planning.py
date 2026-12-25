from datetime import date
from .llm import generate_text

def resolve_mode(days_left: int, requested: str) -> str:
    if requested != "auto":
        return requested
    if days_left <= 3:
        return "exam_proximity"
    if days_left <= 14:
        return "regular"
    return "long_term"

def build_plan(data: dict) -> dict:
    exam_date = data["exam_date"]
    if isinstance(exam_date, str):
        exam_date = date.fromisoformat(exam_date)
    days_left = (exam_date - date.today()).days
    if days_left < 0:
        raise ValueError("The exam date is in the past. Provide an upcoming exam date.")
    mode = resolve_mode(days_left, data.get("mode", "auto"))
    minutes = data["available_minutes"]
    tutorials, assignments, pyqs = data["tutorial_questions"], data.get("assignment_tasks", []), data["pyq_topics"]
    formulas, weak = data["formulas"], data["weak_topics"]
    tasks = []
    if mode == "exam_proximity":
        candidates = [
            ("Complete unfinished tutorial questions", tutorials, "tutorial material", "high"),
            ("Complete pending assignment questions", assignments, "assignment material", "high"),
            ("Practice recurring PYQ topics", pyqs, "previous-year papers", "high"),
            ("Revise essential formulas and conditions", formulas, "course material", "high"),
            ("Rapidly revise weak topics: " + ", ".join(weak[:3]), weak, "student profile", "medium"),
        ]
        for title, evidence, source, priority in candidates:
            if evidence:
                refs = sorted({
                    str(item.get("resource_id"))
                    for item in evidence if isinstance(item, dict) and item.get("resource_id") is not None
                })
                tasks.append({
                    "title": title, "duration_minutes": 0, "priority": priority,
                    "source": source, "evidence_count": len(evidence), "source_refs": refs
                })
        if tasks:
            # Keep every block useful; merge low-priority signals if the available time is very short.
            max_blocks = max(1, minutes // 5)
            tasks = tasks[:max_blocks]
            base, remainder = divmod(minutes, len(tasks))
            for index, task in enumerate(tasks):
                task["duration_minutes"] = base + (1 if index < remainder else 0)
    elif mode == "regular":
        candidates = [
            ("Review priority syllabus concepts: " + ", ".join(data.get("syllabus_topics", [])[:3]),
             data.get("syllabus_topics", []), "syllabus", "high"),
            ("Work through tutorial questions", tutorials, "tutorial material", "high"),
            ("Complete assignment practice", assignments, "assignment material", "high"),
            ("Practice selected PYQ topics", pyqs, "previous-year papers", "medium"),
            ("Revisit weak topics: " + ", ".join(weak[:3]), weak, "student profile", "medium")
        ]
        for title, evidence, source, priority in candidates:
            if evidence:
                refs = sorted({str(item.get("resource_id")) for item in evidence
                               if isinstance(item, dict) and item.get("resource_id") is not None})
                tasks.append({"title": title, "duration_minutes": 0, "priority": priority,
                              "source": source, "evidence_count": len(evidence), "source_refs": refs})
        if not tasks:
            tasks = [
                {"title": "Review the current syllabus and identify key concepts", "duration_minutes": 0, "priority": "high", "source": "regular strategy"},
                {"title": "Practise a focused set of course questions", "duration_minutes": 0, "priority": "high", "source": "regular strategy"},
                {"title": "Use active recall to check understanding", "duration_minutes": 0, "priority": "medium", "source": "regular strategy"}
            ]
        tasks = tasks[:max(1, minutes // 5)]
        base, remainder = divmod(minutes, len(tasks))
        for index, task in enumerate(tasks):
            task["duration_minutes"] = base + (1 if index < remainder else 0)
    else:
        topics = data.get("syllabus_topics", [])
        focus = topics[:4]
        candidates = [
            ("Learn core concepts: " + ", ".join(focus[:2]), focus[:2], "syllabus", "high"),
            ("Practise foundational questions", tutorials[:4] or assignments[:4], "course practice", "medium"),
            ("Spaced revision of weak areas: " + ", ".join(weak[:3]), weak, "student profile", "medium")
        ]
        for title, evidence, source, priority in candidates:
            if evidence:
                refs = sorted({str(item.get("resource_id")) for item in evidence
                               if isinstance(item, dict) and item.get("resource_id") is not None})
                tasks.append({"title": title, "duration_minutes": 0, "priority": priority,
                              "source": source, "evidence_count": len(evidence), "source_refs": refs})
        if not tasks:
            tasks = [
                {"title": "Build conceptual foundations for " + data["subject"], "duration_minutes": 0, "priority": "high", "source": "long-term strategy"},
                {"title": "Work through a guided example and explain each step", "duration_minutes": 0, "priority": "medium", "source": "long-term strategy"},
                {"title": "Schedule spaced recall of previously studied concepts", "duration_minutes": 0, "priority": "medium", "source": "long-term strategy"}
            ]
        tasks = tasks[:max(1, minutes // 5)]
        base, remainder = divmod(minutes, len(tasks))
        for index, task in enumerate(tasks):
            task["duration_minutes"] = base + (1 if index < remainder else 0)
    if not tasks:
        if mode == "exam_proximity":
            tasks = [
                {"title": "Finish the highest-priority tutorial questions", "duration_minutes": 0, "priority": "high", "source": "exam-proximity strategy"},
                {"title": "Attempt relevant previous-year questions", "duration_minutes": 0, "priority": "high", "source": "exam-proximity strategy"},
                {"title": "Rapidly revise essential formulas and definitions", "duration_minutes": 0, "priority": "high", "source": "exam-proximity strategy"}
            ]
        else:
            tasks = [{"title": "Review course material and identify pending questions", "duration_minutes": 0, "priority": "medium", "source": "fallback"}]
        base, remainder = divmod(minutes, len(tasks))
        for index, task in enumerate(tasks):
            task["duration_minutes"] = base + (1 if index < remainder else 0)
    return {
        "agent": "Academic Planning Agent", "subject": data["subject"], "mode": mode,
        "days_until_exam": days_left, "available_minutes": minutes,
        "planned_minutes": sum(task["duration_minutes"] for task in tasks), "tasks": tasks,
        "evidence_summary": {
            "tutorial_items": len(tutorials), "assignment_items": len(assignments),
            "pyq_records": len(pyqs), "formula_items": len(formulas),
            "self_reported_weak_topics": len(weak)
        },
        "guardrails": ["PYQ recurrence informs revision priority; it does not predict or guarantee exam questions.", "Prioritization depends on the materials and profile information supplied."]
    }

def generate_plan(data: dict) -> dict:
    result = build_plan(data)
    try:
        result["explanation"] = generate_text("Explain this study plan in under 100 words. Do not invent evidence or predict exam questions. Plan: " + str(result))
        result["ai_enhanced"] = True
    except RuntimeError as exc:
        result["explanation"] = "A deterministic evidence-based schedule was generated. " + str(exc)
        result["ai_enhanced"] = False
    return result
