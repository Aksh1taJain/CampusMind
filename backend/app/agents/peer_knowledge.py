from sqlalchemy import or_
from ..models import PeerKnowledgePost


def retrieve_peer_knowledge(db, college: str, department: str = "", semester: str = "", subject: str = "") -> dict:
    if not college.strip():
        return {
            "agent": "Peer Knowledge Agent",
            "posts": [],
            "message": "A college name is required to retrieve college-specific peer knowledge."
        }
    query = db.query(PeerKnowledgePost).filter(PeerKnowledgePost.college == college)
    if department:
        query = query.filter(or_(PeerKnowledgePost.department == department, PeerKnowledgePost.department == ""))
    if semester:
        query = query.filter(or_(PeerKnowledgePost.semester == semester, PeerKnowledgePost.semester == ""))
    if subject:
        query = query.filter(or_(PeerKnowledgePost.subject == subject, PeerKnowledgePost.subject == ""))
    rows = query.order_by(PeerKnowledgePost.created_at.desc()).limit(10).all()
    return {
        "agent": "Peer Knowledge Agent",
        "posts": [{
            "id": row.id, "title": row.title, "body": row.body,
            "subject": row.subject, "department": row.department, "author_key": row.author_key,
            "semester": row.semester, "verification_status": row.verification_status,
            "created_at": row.created_at.isoformat()
        } for row in rows],
        "message": "Posts are community contributions, not official college policy. Check verification status before relying on them."
            if rows else "No matching peer posts exist yet. CampusMind will not fabricate college-specific answers."
    }
