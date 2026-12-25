from datetime import date
from typing import Literal
from pydantic import BaseModel, Field

class SubjectInput(BaseModel):
    name: str
    exam_date: date | None = None
    proficiency: Literal["beginner", "intermediate", "advanced"] = "intermediate"
    weak_topics: list[str] = []

class ProfileInput(BaseModel):
    student_key: str = Field(min_length=1, max_length=120)
    college: str = ""
    department: str = ""
    semester: str = ""
    daily_study_minutes: int = Field(default=180, ge=15, le=960)
    preferred_start: str = "09:00"
    preferred_end: str = "21:00"
    subjects: list[SubjectInput] = []

class PlanningRequest(BaseModel):
    student_key: str = "demo-student"
    subject: str
    exam_date: date
    available_minutes: int = Field(default=180, ge=15, le=960)
    proficiency: str = "intermediate"
    weak_topics: list[str] = []
    syllabus_topics: list[str] = []
    tutorial_questions: list[dict] = []
    assignment_tasks: list[dict] = []
    pyq_topics: list[dict] = []
    formulas: list[str] = []
    mode: Literal["auto", "long_term", "regular", "exam_proximity"] = "auto"

class ChatRequest(BaseModel):
    student_key: str = "demo-student"
    question: str = Field(min_length=2, max_length=4000)
    subject: str = ""
    resource_ids: list[int] = []
    mode: Literal["detailed", "quick_revision"] = "detailed"


class OrchestratorRequest(BaseModel):
    student_key: str = "demo-student"
    college: str = ""
    department: str = ""
    semester: str = ""
    subject: str
    exam_date: date
    question: str | None = None
    available_minutes: int = Field(default=180, ge=15, le=960)
    proficiency: str = "intermediate"
    weak_topics: list[str] = []
    syllabus_topics: list[str] = []
    tutorial_questions: list[dict] = []
    assignment_tasks: list[dict] = []
    pyq_topics: list[dict] = []
    formulas: list[str] = []
    include_peer_knowledge: bool = True
    include_progress: bool = True
    mode: Literal["auto", "long_term", "regular", "exam_proximity"] = "auto"


class StudySessionCreate(BaseModel):
    student_key: str = "demo-student"
    subject: str
    title: str
    session_type: str = "study"
    scheduled_date: date
    start_time: str = "09:00"
    duration_minutes: int = Field(default=30, ge=5, le=600)
    priority: Literal["low", "medium", "high"] = "medium"
    source_refs: list[str] = []


class StudySessionUpdate(BaseModel):
    status: Literal["planned", "in_progress", "completed", "skipped"] | None = None
    title: str | None = None
    scheduled_date: date | None = None
    start_time: str | None = None
    duration_minutes: int | None = Field(default=None, ge=5, le=600)


class ProgressEventCreate(BaseModel):
    student_key: str = "demo-student"
    subject: str
    topic: str = ""
    event_type: Literal["session_completed", "assessment", "revision", "topic_mastered"] = "session_completed"
    score_percent: int | None = Field(default=None, ge=0, le=100)
    duration_minutes: int = Field(default=0, ge=0, le=600)
    notes: str = ""


class PeerPostCreate(BaseModel):
    college: str
    department: str = ""
    semester: str = ""
    subject: str = ""
    title: str
    body: str
    author_key: str = "student"


class AgentRunRequest(BaseModel):
    student_key: str = "demo-student"
    college: str = ""
    department: str = ""
    semester: str = ""
    subject: str
    exam_date: date | None = None
    available_minutes: int | None = Field(default=None, ge=15, le=960)
    preferred_start: str | None = None
    preferred_end: str | None = None
    proficiency: str = "intermediate"
    weak_topics: list[str] = []
    syllabus_topics: list[str] = []
    tutorial_questions: list[dict] = []
    assignment_tasks: list[dict] = []
    pyq_topics: list[dict] = []
    formulas: list[str] = []
    question: str | None = None
    mode: Literal["auto", "long_term", "regular", "exam_proximity"] = "auto"


class PlanRevisionRequest(BaseModel):
    student_key: str = Field(min_length=1, max_length=120)
    subject: str = Field(min_length=1, max_length=200)
    request: str = Field(min_length=3, max_length=2000)
    exam_date: date | None = None
    available_minutes: int = Field(default=180, ge=15, le=960)

class ExplainResourceRequest(BaseModel):
    student_key: str = Field(min_length=1, max_length=120)
    resource_id: int
