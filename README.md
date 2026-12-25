# CampusMind 
### Your AI-Powered Academic Learning Companion

CampusMind is an intelligent academic learning and planning platform designed to help college students organise their studies, understand course materials, prepare for examinations, and collaborate with their college community.

Instead of relying on a single chatbot, CampusMind uses a coordinated multi-agent AI architecture where specialised agents work together to deliver personalised academic assistance.

---
## Prototype Link: 
https://campusmind-ai-eight.vercel.app/

---
##  Key Features

### 1.  Multi-Agent AI Academic System

CampusMind consists of five specialised AI agents:

**1. Resource Intelligence Agent**
- Processes uploaded lecture notes, PDFs, PPTs, tutorials, assignments and previous-year question papers.
- Extracts and organises academic content.
- Maps resources to subjects, topics and syllabus areas.
- Identifies recurring topics and patterns in previous-year questions.
- Helps students discover relevant learning resources.

**2. Academic Planning Agent**
- Creates personalised study schedules based on subjects, exam dates, available study hours and learning preferences.
- Supports three preparation strategies:
  - **Long-Term Preparation:** Focuses on conceptual understanding, foundations, worked examples and spaced revision.
  - **Regular Preparation:** Balances syllabus coverage, practice questions, revision and consistent progress.
  - **Exam Proximity:** Prioritises unfinished tutorials, important practice questions, previous-year questions and essential formulas for rapid revision.
- Includes a conversational planning assistant that allows students to request changes to their schedules.
- Revises upcoming study sessions based on changing priorities and available time.

**3. Adaptive Learning Agent**
- Explains uploaded lecture notes and academic resources in a structured, easy-to-understand format.
- Generates topic-wise explanations, examples, formulas and practice questions.
- Provides an interactive AI Tutor for asking questions about uploaded materials.
- Adjusts explanation depth according to the student's preparation mode.
- Supports quick revision and detailed learning.

**4. Peer Knowledge Agent**
- Provides a college-specific academic discussion space.
- Allows students to create discussions, ask questions and share academic resources.
- Encourages peer-to-peer learning and knowledge sharing.
- Distinguishes community contributions from verified academic information.

**5. Learning Progress Agent**
- Tracks completed and pending study sessions.
- Monitors learning activity and academic progress.
- Identifies topics requiring additional attention.
- Provides progress summaries to help students stay consistent.

### 2.  Academic Resource Hub
- Upload lecture notes, PDFs, PowerPoint presentations, tutorials, assignments and PYQs.
- Organise resources by subject and resource category.
- Enter custom subject names.
- Maintain private and community-shared resources.
- Search, access and manage uploaded learning materials.
- Generate AI-powered explanations of lecture notes.

### 3.  Intelligent Study Planner
- Personalised study schedules based on individual academic requirements.
- Exam-aware preparation strategies.
- Interactive study-session management.
- Ability to mark sessions as completed.
- Conversational AI-based schedule modifications.
- Adaptation to changing study availability and priorities.

### 4.  AI Learning Workspace
- Interactive AI Tutor grounded in uploaded academic resources.
- Automatic structured explanations for uploaded lecture notes.
- Detailed learning and quick revision modes.
- Topic-based practice questions and formula revision.
- Source references for resource-grounded answers.

### 5.  College Community
- College-specific academic discussions.
- Create and participate in discussions.
- Share knowledge, questions and learning resources.
- Access peer-contributed academic information.

### 6.  Learning Dashboard
- Overview of academic activity.
- Study-session completion tracking.
- Learning progress summaries.
- Subject-wise study organisation.
- Visibility into upcoming academic tasks.

---

## 🏗️ System Architecture

CampusMind follows a multi-agent architecture in which specialised agents handle different academic responsibilities.

```text
                 STUDENT
                    |
                    v
             CAMPUSMIND UI
                    |
          +---------+---------+
          |                   |
          v                   v
    RESOURCE HUB         STUDY PLANNER
          |                   |
          v                   v
   RESOURCE INTELLIGENCE   ACADEMIC PLANNING
          |                   |
          +---------+---------+
                    |
                    v
             ADAPTIVE LEARNING
                    |
          +---------+---------+
          |                   |
          v                   v
     AI TUTOR            NOTE EXPLANATIONS

          PEER KNOWLEDGE
                 |
                 v
          COLLEGE COMMUNITY

          LEARNING PROGRESS
                 |
                 v
          PROGRESS TRACKING
```

The agents use shared academic resources and student context to support personalised learning workflows.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, Tailwind CSS |
| Backend | Python, FastAPI |
| AI Integration | Google Gemini API |
| AI Architecture | Multi-agent architecture |
| Database | SQLite, SQLAlchemy |
| Document Processing | PyMuPDF, python-pptx |
| API Communication | REST APIs |

---

## 🚀 Getting Started

### Prerequisites
- Node.js 18+
- Python 3.10+
- Git
- Google Gemini API key

### 1. Clone the repository

```bash
git clone https://github.com/Aksh1taJain/CampusMind.git
cd CampusMind
```

### 2. Backend Setup

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure your `backend/.env`:

```env
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Start the backend:

```powershell
uvicorn app.main:app --reload --port 8000
```

### 3. Frontend Setup

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the local URL provided by Vite, normally:

`http://localhost:5173`

---

## 📁 Project Structure

```text
CampusMind/
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   ├── services/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── .gitignore
└── README.md
```

---

##  Our Vision

CampusMind aims to make academic learning more organised, adaptive and accessible by bringing study planning, resource management, AI-powered explanations, peer collaboration and progress tracking into one unified platform.

**One platform. Five AI agents. A smarter way to learn.**

---

