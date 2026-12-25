import React, { useEffect, useMemo, useState } from "react";
import {
  LayoutDashboard, CalendarDays, BookOpen, Library, Users, ChartNoAxesCombined,
  Settings, Search, Bell, ChevronDown, ChevronRight, Plus, ArrowUpRight,
  Clock3, Check, Circle, FileText, FileUp, Sparkles, Brain, Target, Flame,
  MoreHorizontal, Bookmark, MessageCircle, ThumbsUp, Send, SlidersHorizontal,
  GraduationCap, PanelLeftClose, Menu, X, Play, RotateCcw, ClipboardList,
  CalendarClock, Zap, ShieldCheck, CircleHelp, CheckCircle2, AlertCircle
} from "lucide-react";
import {
  ResponsiveContainer, AreaChart, Area, XAxis, YAxis, Tooltip, CartesianGrid,
  BarChart, Bar
} from "recharts";

const nav = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "Study planner", icon: CalendarDays },
  { label: "My subjects", icon: BookOpen },
  { label: "Resource library", icon: Library },
  { label: "Community", icon: Users },
  { label: "Learning progress", icon: ChartNoAxesCombined }
];

const initialTasks = [
  { id: 1, time: "09:00 AM", title: "Finish Tutorial 4 — Neural Networks", detail: "Deep Learning for NLP · 6 questions", tag: "Tutorial", color: "violet", done: true, duration: "45 min" },
  { id: 2, time: "10:00 AM", title: "Revise attention mechanisms", detail: "Lecture 8 slides · focus on equations", tag: "Revision", color: "blue", done: false, duration: "35 min" },
  { id: 3, time: "11:00 AM", title: "Solve PYQ set — 2024", detail: "Deep Learning for NLP · 4 questions", tag: "Practice", color: "amber", done: false, duration: "50 min" },
  { id: 4, time: "02:30 PM", title: "Generative models: quick recap", detail: "GANs, VAE and evaluation metrics", tag: "Quick review", color: "green", done: false, duration: "30 min" }
];

const sampleResources = [
  { name: "Deep Learning for NLP — Unit 4", type: "PDF", meta: "Lecture notes · 32 pages", subject: "Deep Learning for NLP", date: "Added today", color: "rose" },
  { name: "Tutorial Sheet 05", type: "PDF", meta: "12 questions · Attention", subject: "Deep Learning for NLP", date: "Added yesterday", color: "blue" },
  { name: "End Semester PYQ 2024", type: "PDF", meta: "Previous year paper", subject: "Generative AI", date: "Added 2 days ago", color: "amber" },
  { name: "Generative Models — Lecture 9", type: "PPT", meta: "Lecture slides · 24 slides", subject: "Generative AI", date: "Added 3 days ago", color: "violet" }
];

const subjectData = [
  { name: "Deep Learning for NLP", code: "CSE 704", progress: 68, next: "Exam in 2 days", tone: "violet", topics: "8 of 12 topics" },
  { name: "Generative AI", code: "CSE 712", progress: 42, next: "Exam in 6 days", tone: "blue", topics: "5 of 12 topics" },
  { name: "Computer Vision", code: "CSE 706", progress: 84, next: "Exam in 11 days", tone: "green", topics: "10 of 12 topics" }
];

const trend = [
  { day: "Mon", hours: 1.8 }, { day: "Tue", hours: 2.6 }, { day: "Wed", hours: 2.1 },
  { day: "Thu", hours: 3.4 }, { day: "Fri", hours: 2.8 }, { day: "Sat", hours: 4.2 }, { day: "Sun", hours: 3.2 }
];

function cx(...classes) { return classes.filter(Boolean).join(" "); }

function Sidebar({ active, setActive, mobileOpen, setMobileOpen }) {
  return <>
    {mobileOpen && <div className="mobile-scrim" onClick={() => setMobileOpen(false)} />}
    <aside className={cx("sidebar", mobileOpen && "sidebar-open")}>
      <div className="brand"><div className="brand-mark"><GraduationCap size={21}/></div><span>campus<span className="brand-light">mind</span></span><button className="mobile-close" onClick={() => setMobileOpen(false)}><X size={18}/></button></div>
      <div className="workspace-label">WORKSPACE</div>
      <div className="nav-list">{nav.map(item => {
        const Icon = item.icon;
        return <button key={item.label} className={cx("nav-item", active === item.label && "active")} onClick={() => { setActive(item.label); setMobileOpen(false); }}>
          <Icon size={18}/><span>{item.label}</span>{item.label === "Community" && <span className="nav-dot"/>}
        </button>;
      })}</div>
      <div className="sidebar-bottom">
        <div className="streak-card"><div className="streak-icon"><Flame size={18}/></div><div><strong>7-day streak</strong><span>You're building a habit!</span></div></div>
        <button className="nav-item"><Settings size={18}/><span>Settings</span></button>
        <div className="profile-mini"><div className="avatar">AJ</div><div className="profile-copy"><strong>Akshita Jain</strong><span>Computer Science · Sem 8</span></div><MoreHorizontal size={18} className="muted"/></div>
      </div>
    </aside>
  </>;
}

function Header({ title, setMobileOpen }) {
  return <header className="topbar">
    <div className="topbar-left"><button className="menu-button" onClick={() => setMobileOpen(true)}><Menu size={20}/></button><div className="breadcrumb">Workspace <ChevronRight size={14}/> <strong>{title}</strong></div></div>
    <div className="topbar-actions"><div className="search-box"><Search size={16}/><input placeholder="Search anything..." /><kbd>⌘ K</kbd></div><button className="icon-button notification"><Bell size={18}/><i/></button><div className="top-avatar">AJ</div></div>
  </header>;
}

function SectionHeading({ eyebrow, title, description, action }) {
  return <div className="section-heading"><div>{eyebrow && <div className="eyebrow">{eyebrow}</div>}<h1>{title}</h1>{description && <p>{description}</p>}</div>{action}</div>;
}

function StatCard({ icon: Icon, label, value, note, tone, trendText }) {
  return <div className="stat-card"><div className="stat-top"><div className={cx("stat-icon", tone)}><Icon size={19}/></div>{trendText && <span className="trend">{trendText}</span>}</div><div className="stat-value">{value}</div><div className="stat-label">{label}</div><div className="stat-note">{note}</div></div>;
}

function ProgressBar({ value, tone = "violet" }) {
  return <div className="progress-track"><div className={cx("progress-fill", tone)} style={{ width: `${value}%` }}/></div>;
}

function PlannerPreview({ tasks, toggleTask, openPlanner }) {
  return <section className="panel planner-panel">
    <div className="panel-header"><div><div className="panel-title">Today's study plan</div><div className="panel-subtitle">A focused plan, built around your priorities</div></div><button className="text-button" onClick={openPlanner}>View full plan <ArrowUpRight size={15}/></button></div>
    <div className="task-list">{tasks.map(task => <div className={cx("task-row", task.done && "task-done")} key={task.id}>
      <div className="task-time">{task.time}</div><button className={cx("task-check", task.done && "checked")} onClick={() => toggleTask(task.id)} aria-label="Toggle task">{task.done ? <Check size={14}/> : <Circle size={17}/>}</button>
      <div className="task-main"><strong>{task.title}</strong><span>{task.detail}</span></div><span className={cx("tag", task.color)}>{task.tag}</span><span className="task-duration"><Clock3 size={13}/>{task.duration}</span>
    </div>)}</div>
    <div className="plan-footer"><span><CheckCircle2 size={15}/> {tasks.filter(t => t.done).length} of {tasks.length} sessions completed</span><span>{Math.round(tasks.filter(t => t.done).length / tasks.length * 100)}% done</span></div>
    <ProgressBar value={tasks.filter(t => t.done).length / tasks.length * 100}/>
  </section>;
}

function PriorityCard({ openPlanner }) {
  return <section className="priority-card">
    <div className="priority-top"><div className="priority-icon"><Zap size={17}/></div><span>EXAM MODE ACTIVE</span><span className="priority-pulse"/></div>
    <h3>Deep Learning for NLP</h3><div className="exam-count"><strong>02</strong><span>days<br/>to exam</span></div>
    <p>Your time is limited. Let's focus on the work that matters most.</p>
    <div className="priority-divider"/>
    <div className="priority-metrics"><div><strong>6</strong><span>Tutorial questions left</span></div><div><strong>4</strong><span>High-priority topics</span></div></div>
    <button className="priority-button" onClick={openPlanner}>Open exam plan <ArrowUpRight size={16}/></button>
  </section>;
}

function ResourceMini({ item }) {
  return <div className="resource-row"><div className={cx("file-icon", item.color)}><FileText size={18}/></div><div className="resource-copy"><strong>{item.name}</strong><span>{item.meta}</span></div><button className="more-button"><MoreHorizontal size={18}/></button></div>;
}

function Dashboard({ tasks, toggleTask, setActive, setShowUpload, resources }) {
  return <div className="page-content">
    <SectionHeading eyebrow="THURSDAY, DECEMBER 25, 2026" title="Good afternoon, Akshita 👋" description="Small, consistent steps make big academic wins. Here's your day at a glance." action={<button className="primary-button" onClick={() => setShowUpload(true)}><Plus size={17}/> Add resource</button>}/>
    <div className="stats-grid">
      <StatCard icon={CalendarDays} label="Upcoming exams" value="03" note="Next one in 2 days" tone="violet" trendText="On track"/>
      <StatCard icon={Clock3} label="Study time this week" value="18.5h" note="2.5 hours above last week" tone="blue" trendText="+16%"/>
      <StatCard icon={Target} label="Topics completed" value="23/36" note="Across all your subjects" tone="green"/>
      <StatCard icon={Flame} label="Current streak" value="7 days" note="Your best is 12 days" tone="amber"/>
    </div>
    <div className="dashboard-grid">
      <div className="main-column"><PlannerPreview tasks={tasks} toggleTask={toggleTask} openPlanner={() => setActive("Study planner")}/>
        <section className="panel subjects-panel"><div className="panel-header"><div><div className="panel-title">Your subjects</div><div className="panel-subtitle">Keep an eye on your semester progress</div></div><button className="text-button" onClick={() => setActive("My subjects")}>All subjects <ArrowUpRight size={15}/></button></div>
          <div className="subject-list">{subjectData.map(s => <div className="subject-row" key={s.name}><div className={cx("subject-symbol", s.tone)}><BookOpen size={17}/></div><div className="subject-info"><strong>{s.name}</strong><span>{s.code} · {s.topics}</span></div><div className="subject-progress"><div><span>{s.progress}% complete</span><span>{s.next}</span></div><ProgressBar value={s.progress} tone={s.tone}/></div><ChevronRight size={17} className="muted"/></div>)}</div>
        </section>
      </div>
      <div className="side-column"><PriorityCard openPlanner={() => setActive("Study planner")}/>
        <section className="panel resources-panel"><div className="panel-header"><div><div className="panel-title">Recently added</div><div className="panel-subtitle">Your study materials</div></div><button className="icon-button small" onClick={() => setActive("Resource library")}><ArrowUpRight size={16}/></button></div>{resources.slice(0,3).map(r => <ResourceMini key={r.id || r.name} item={r}/>)}<button className="view-all" onClick={() => setActive("Resource library")}>Browse resource library <ChevronRight size={15}/></button></section>
        <section className="tip-card"><div className="tip-icon"><Sparkles size={17}/></div><div><strong>A little study tip</strong><p>Try active recall after each topic. Close your notes and explain the concept in your own words.</p></div></section>
      </div>
    </div>
  </div>;
}

function PlanRevisionChat({onRevise,isRevising,result}) {
  const [request,setRequest]=useState("");
  return <><form className="add-session" onSubmit={e=>{e.preventDefault();if(request.trim())onRevise(request);}}><input value={request} onChange={e=>setRequest(e.target.value)} placeholder="e.g. I have only 1 hour tomorrow; move the PYQ practice to Friday..."/><button className="primary-button" disabled={isRevising||!request.trim()}>{isRevising?"Revising…":"Revise plan"} <Send size={15}/></button></form>{result&&<div className="tutor-answer"><strong>Updated plan</strong><p>{result.message}</p>{result.sessions?.map((x,i)=><div className="full-task" key={x.id||i}><div className="full-task-copy"><strong>{x.title}</strong><span>{x.scheduled_date} · {x.start_time} · {x.duration_minutes} min</span></div></div>)}</div>}</>;
}

function PlannerPage({ tasks, toggleTask, onAddSession, onGeneratePlan, isGenerating, examDate, setExamDate,
  availableMinutes, setAvailableMinutes, selectedSubject, setSelectedSubject, agentMessage,
  onAskTutor, isAskingTutor, tutorResult, onRevisePlan, isRevisingPlan, planRevisionResult }) {
  const [tutorQuestion,setTutorQuestion]=useState("");
  const [mode, setMode] = useState("Exam proximity");
  const [showAdd, setShowAdd] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const completed = tasks.filter(t => t.done).length;
  async function addTask(e) { e.preventDefault(); if (!newTitle.trim()) return; await onAddSession(newTitle); setNewTitle(""); setShowAdd(false); }
  return <div className="page-content"><SectionHeading eyebrow="YOUR PERSONALIZED ROUTINE" title="Study planner" description="Your plan adapts to your exam timeline, available hours and learning progress." action={<button className="primary-button" onClick={() => setShowAdd(!showAdd)}><Plus size={17}/> Add session</button>}/>
    <div className="planner-banner"><div className="banner-symbol"><Brain size={23}/></div><div className="banner-copy"><strong>Academic Planning Agent</strong><p>Generate a plan to coordinate resource analysis, exam-aware scheduling, adaptive learning, peer knowledge and progress tracking for {selectedSubject}.</p></div><span className="live-label"><i/> ACTIVE</span></div>
    <div className="mode-panel panel" style={{alignItems:"center",flexWrap:"wrap",gap:14}}>
      <label className="field-label" style={{margin:0,minWidth:190}}>Subject
        <select value={selectedSubject} onChange={e=>setSelectedSubject(e.target.value)}>
          {subjectData.map(item=><option key={item.name}>{item.name}</option>)}
        </select>
      </label>
      <label className="field-label" style={{margin:0}}>Exam date
        <input type="date" value={examDate} onChange={e=>setExamDate(e.target.value)} />
      </label>
      <label className="field-label" style={{margin:0,width:130}}>Study minutes/day
        <input type="number" min="15" max="960" value={availableMinutes} onChange={e=>setAvailableMinutes(Number(e.target.value))}/>
      </label>
      <button className="primary-button" disabled={isGenerating || !examDate} onClick={()=>onGeneratePlan(mode==="Long-term"?"long_term":mode==="Regular"?"regular":"exam_proximity")}>
        {isGenerating ? "Generating..." : "Generate AI plan"} <Sparkles size={15}/>
      </button>
    </div>
    {agentMessage && <div className="evidence-note"><Brain size={17}/><span>{agentMessage}</span></div>}
    <div className="mode-panel panel"><div><div className="panel-title">Preparation strategy</div><div className="panel-subtitle">Switch modes to preview how the agent adapts your learning.</div></div><div className="mode-switch">{["Long-term","Regular","Exam proximity"].map(m => <button key={m} className={mode===m?"selected":""} onClick={() => setMode(m)}>{m}</button>)}</div></div>
    <div className="mode-explanation panel"><div className="mode-icon"><Sparkles size={19}/></div><div><strong>{mode} mode</strong><p>{mode==="Long-term" ? "Build strong foundations with detailed explanations, prerequisite concepts, examples, spaced revision and practice." : mode==="Regular" ? "Balance syllabus coverage with tutorial questions, key concepts, formula applications and previous-year questions." : "Focus on unfinished tutorial questions, relevant PYQs, essential formulas and concise explanations. Lower-priority material is deferred."}</p></div></div>
    {showAdd && <form className="add-session panel" onSubmit={addTask}><input value={newTitle} onChange={e=>setNewTitle(e.target.value)} placeholder="What do you want to study?" autoFocus/><button className="primary-button" type="submit">Save session</button></form>}
    <section className="panel full-plan"><div className="panel-header"><div><div className="panel-title">Your saved study schedule</div><div className="panel-subtitle">{completed} of {tasks.length} sessions completed · changes are saved to SQLite</div></div><span className="tag violet">Today's plan</span></div>
      {tasks.map(t => <div className={cx("full-task", t.done && "task-done")} key={t.id}><div className="full-task-time">{t.time}</div><button className={cx("task-check", t.done && "checked")} onClick={() => toggleTask(t.id)}>{t.done?<Check size={14}/>:<Circle size={17}/>}</button><div className="full-task-copy"><strong>{t.title}</strong><span>{t.detail}</span><div className="full-task-meta"><span className={cx("tag",t.color)}>{t.tag}</span><span><Clock3 size={13}/> {t.duration}</span></div></div><button className="more-button"><MoreHorizontal size={18}/></button></div>)}
    </section>
    <section className="panel tutor-panel plan-chat-panel">
      <div className="panel-header"><div><div className="panel-title">Adjust your study plan</div><div className="panel-subtitle">Tell the Academic Planning Agent what changed and it will revise your saved schedule.</div></div><span className="tag blue">Plan assistant</span></div>
      <PlanRevisionChat onRevise={onRevisePlan} isRevising={isRevisingPlan} result={planRevisionResult}/>
    </section>
    <section className="panel tutor-panel">
      <div className="panel-header"><div><div className="panel-title">Ask your course materials</div><div className="panel-subtitle">The Adaptive Learning Agent answers using your uploaded resources.</div></div><span className="tag violet">AI tutor</span></div>
      <form className="add-session" onSubmit={e=>{e.preventDefault();if(tutorQuestion.trim())onAskTutor(tutorQuestion);}}>
        <input value={tutorQuestion} onChange={e=>setTutorQuestion(e.target.value)} placeholder="e.g. Explain packet switching with an example..." />
        <button className="primary-button" type="submit" disabled={isAskingTutor || !tutorQuestion.trim()}>{isAskingTutor?"Thinking...":"Ask AI"} <Send size={15}/></button>
      </form>
      {tutorResult&&<div className="tutor-answer"><strong>Answer</strong><p>{tutorResult.answer || tutorResult.message}</p>{tutorResult.sources?.length>0&&<div className="tutor-sources"><strong>Sources</strong>{tutorResult.sources.map((source,i)=><span key={i}>{source.filename} · {source.locator}</span>)}</div>}</div>}
    </section>
    <div className="evidence-note"><ShieldCheck size={17}/><span><strong>Evidence-aware prioritization:</strong> Topic priority is based on your uploaded tutorials, syllabus coverage and available PYQ patterns — not a guarantee of exam questions.</span></div>
  </div>;
}

function SubjectsPage() {
  return <div className="page-content"><SectionHeading eyebrow="SEMESTER 8 · COMPUTER SCIENCE" title="My subjects" description="Your courses, progress and upcoming assessments." action={<button className="primary-button"><Plus size={17}/> Add subject</button>}/><div className="subject-cards">{subjectData.map((s,i)=><div className="panel subject-card" key={s.name}><div className={cx("subject-symbol large",s.tone)}><BookOpen size={20}/></div><div className="subject-card-code">{s.code}</div><h3>{s.name}</h3><p>{s.topics} covered so far</p><ProgressBar value={s.progress} tone={s.tone}/><div className="subject-card-bottom"><span>{s.progress}% complete</span><span>{s.next}</span></div><button className="subject-open">Open subject <ArrowUpRight size={15}/></button></div>)}</div><div className="panel syllabus-panel"><div className="panel-title">Topic checklist · Deep Learning for NLP</div><div className="panel-subtitle">Track what you've covered and what needs attention.</div>{["Word embeddings and representations","Recurrent neural networks","Sequence-to-sequence models","Attention mechanisms","Transformers and self-attention","Evaluation metrics"].map((x,i)=><div className="syllabus-row" key={x}><span className={cx("syllabus-check",i<4&&"done")}>{i<4?<Check size={13}/>:<Circle size={13}/>}</span><span>{x}</span>{i===4&&<span className="tag amber">Needs revision</span>}</div>)}</div></div>;
}

function ResourcesPage({ setShowUpload, resources, onExplainResource, explainingId, explanation }) {
  const [filter,setFilter] = useState("All resources");
  const [query,setQuery] = useState("");
  const filtered = resources.filter(r => (filter==="All resources" || r.type===filter) && (r.name+r.subject+r.resource_type).toLowerCase().includes(query.toLowerCase()));
  return <div className="page-content"><SectionHeading eyebrow="YOUR ACADEMIC KNOWLEDGE BASE" title="Resource library" description="Keep lecture notes, tutorials, PYQs and reference material in one searchable place." action={<button className="primary-button" onClick={() => setShowUpload(true)}><FileUp size={17}/> Upload resource</button>}/>
    <div className="resource-summary"><div><strong>24</strong><span>Total resources</span></div><div><strong>08</strong><span>Lecture notes</span></div><div><strong>09</strong><span>Tutorials & assignments</span></div><div><strong>07</strong><span>PYQ papers</span></div></div>
    <div className="panel library-panel"><div className="library-toolbar"><div className="search-box library-search"><Search size={16}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search your resources..."/></div><div className="filter-tabs">{["All resources","PDF","PPTX"].map(f=><button className={filter===f?"selected":""} key={f} onClick={()=>setFilter(f)}>{f}</button>)}</div><button className="icon-button small"><SlidersHorizontal size={16}/></button></div>
      <div className="resource-table-head"><span>RESOURCE NAME</span><span>SUBJECT</span><span>ADDED</span><span>TYPE</span><span/></div>{filtered.map(r=><div className="resource-table-row" key={r.name}><div className="resource-table-name"><div className={cx("file-icon",r.color)}><FileText size={18}/></div><div><strong>{r.name}</strong><span>{r.meta}</span></div></div><span className="resource-subject">{r.subject}</span><span className="resource-date">{r.date}</span><span className="tag neutral">{r.resource_type || r.type}</span><button className="text-button" disabled={explainingId===r.id} onClick={()=>onExplainResource(r)}>{explainingId===r.id?"Explaining…":"Explain notes"}</button></div>)}{filtered.length===0&&<div className="empty-state">No resources match your search.</div>}
    {explanation&&<section className="panel tutor-answer resource-explanation"><div className="panel-title">Your notes, explained</div><p>{explanation.explanation}</p>{explanation.sources?.map((x,i)=><span className="tag neutral" key={i}>{x.filename} · {x.locator}</span>)}</section>}</div><div className="upload-drop" onClick={() => setShowUpload(true)}><div className="upload-icon"><FileUp size={21}/></div><strong>Have more material to add?</strong><span>Upload lecture notes, tutorial sheets, PDFs or presentations.</span><button className="text-button">Upload a resource <ArrowUpRight size={15}/></button></div>
  </div>;
}

function CommunityPage({ posts, onCreatePost, isCreatingPost }) {
  const [tab,setTab]=useState("For you");
  const [liked,setLiked]=useState([]);
  const [showComposer,setShowComposer]=useState(false);
  const [postTitle,setPostTitle]=useState("");
  const [postBody,setPostBody]=useState("");
  const [postSubject,setPostSubject]=useState("");
  const livePosts = posts.map((p,i)=>({
    ...p, initials: (p.author_key || "ST").slice(0,2).toUpperCase(),
    name: p.author_key || "Student", time: p.created_at ? new Date(p.created_at).toLocaleString() : "Recently",
    votes: 0, replies: 0, verified: p.verification_status || "Community contribution"
  }));
  return <div className="page-content"><SectionHeading eyebrow="LEARN TOGETHER" title="College community" description="Ask questions, share resources and learn from students in your academic network." action={<button className="primary-button" onClick={()=>setShowComposer(v=>!v)}><Plus size={17}/> New discussion</button>}/><div className="community-layout"><div className="community-main">{showComposer&&<form className="panel add-session community-composer" onSubmit={async e=>{e.preventDefault();if(!postTitle.trim()||!postBody.trim())return;await onCreatePost({title:postTitle,body:postBody,subject:postSubject});setPostTitle("");setPostBody("");setPostSubject("");setShowComposer(false);}}><div className="panel-title">Start a discussion</div><input value={postTitle} onChange={e=>setPostTitle(e.target.value)} placeholder="Discussion title" required maxLength={255}/><input value={postSubject} onChange={e=>setPostSubject(e.target.value)} placeholder="Subject (optional)" maxLength={200}/><textarea value={postBody} onChange={e=>setPostBody(e.target.value)} placeholder="What would you like to discuss?" required rows={4}/><div><button className="primary-button" disabled={isCreatingPost}>{isCreatingPost?"Publishing…":"Publish discussion"}</button></div></form>}<div className="community-tabs">{["For you","Recent","Unanswered","Saved"].map(t=><button className={tab===t?"selected":""} key={t} onClick={()=>setTab(t)}>{t}</button>)}</div>{livePosts.map((p,i)=><article className="panel post-card" key={p.id || p.title}><div className="post-author"><div className="avatar">{p.initials}</div><div><strong>{p.name}</strong><span>{p.time} · {p.subject}</span></div><button className="more-button"><MoreHorizontal size={18}/></button></div><h3>{p.title}</h3><p>{p.body}</p><div className="post-footer"><button className={cx("post-action",liked.includes(i)&&"liked")} onClick={()=>setLiked(old=>old.includes(i)?old.filter(x=>x!==i):[...old,i])}><ThumbsUp size={15}/> {p.votes+(liked.includes(i)?1:0)}</button><button className="post-action"><MessageCircle size={15}/> {p.replies} replies</button><span className="verification"><ShieldCheck size={13}/> {p.verified}</span><button className="post-save"><Bookmark size={16}/></button></div></article>)}{livePosts.length===0&&<div className="panel empty-state">No community posts yet. Be the first to share a useful question or resource.</div>}</div><aside className="community-aside panel"><div className="panel-title">Your academic circles</div><div className="panel-subtitle">Spaces based on your subjects</div>{["Deep Learning for NLP","Generative AI","Computer Vision"].map((s,i)=><div className="circle-row" key={s}><div className={cx("circle-avatar",["violet","blue","green"][i])}><BookOpen size={15}/></div><div><strong>{s}</strong><span>{[128,96,114][i]} members</span></div><ChevronRight size={16}/></div>)}<div className="community-guideline"><ShieldCheck size={16}/><p>Community posts are student experiences, not official college policy. Look for verification labels.</p></div></aside></div></div>;
}

function ProgressPage({ summary }) {
  const bars=[{name:"Deep Learning for NLP",value:68,tone:"violet"},{name:"Generative AI",value:42,tone:"blue"},{name:"Computer Vision",value:84,tone:"green"}];
  return <div className="page-content"><SectionHeading eyebrow="YOUR LEARNING JOURNEY" title="Learning progress" description="See how consistently you're learning and where to focus next."/><div className="stats-grid"><StatCard icon={Clock3} label="Total study time" value={`${(summary.minutes_studied/60).toFixed(1)}h`} note="Recorded study time" tone="blue"/><StatCard icon={CheckCircle2} label="Topics mastered" value={String(summary.completed_sessions)} note="Completed study sessions" tone="green"/><StatCard icon={Target} label="Quiz accuracy" value={summary.average_assessment_score == null ? "—" : `${summary.average_assessment_score}%`} note="Recorded assessments" tone="violet"/><StatCard icon={Flame} label="Study streak" value="7 days" note="Keep it going" tone="amber"/></div><div className="progress-grid"><section className="panel chart-panel"><div className="panel-header"><div><div className="panel-title">Study activity</div><div className="panel-subtitle">Hours studied over the last 7 days</div></div><span className="tag green">+16% this week</span></div><div className="chart-wrap"><ResponsiveContainer width="100%" height="100%"><AreaChart data={trend} margin={{top:10,right:10,left:-22,bottom:0}}><defs><linearGradient id="studyFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#453b60" stopOpacity={0.22}/><stop offset="100%" stopColor="#453b60" stopOpacity={0.01}/></linearGradient></defs><CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e5e6e1"/><XAxis dataKey="day" axisLine={false} tickLine={false} tick={{fill:"#777d76",fontSize:12}}/><YAxis axisLine={false} tickLine={false} tick={{fill:"#777d76",fontSize:12}}/><Tooltip/><Area type="monotone" dataKey="hours" stroke="#453b60" strokeWidth={2.5} fill="url(#studyFill)"/></AreaChart></ResponsiveContainer></div></section><section className="panel mastery-panel"><div className="panel-title">Subject mastery</div><div className="panel-subtitle">Topic completion by subject</div>{(summary.topics || []).map((b,i)=><div className="mastery-row" key={b.topic}><div><strong>{b.topic}</strong><span>{b.average_score == null ? `${b.activity_count} activities` : `${b.average_score}%`}</span></div><ProgressBar value={b.average_score ?? Math.min(100,b.activity_count*15)} tone={["violet","blue","green"][i%3]}/></div>)}{(!summary.topics || summary.topics.length===0)&&<p className="panel-subtitle">Topic-level progress will appear after you record revisions or assessments.</p>}<div className="focus-box"><Target size={17}/><div><strong>Recommended focus</strong><span>Revisit attention mechanisms and GAN training stability.</span></div></div></section></div></div>;
}

function UploadModal({ onClose, onUpload, isUploading }) {
  const [file,setFile]=useState(null);
  const [visibility,setVisibility]=useState("Private");
  const [subject,setSubject]=useState("Deep Learning for NLP");
  const [resourceType,setResourceType]=useState("notes");
  const [error,setError]=useState("");
  return <div className="modal-backdrop" onClick={onClose}><div className="modal" onClick={e=>e.stopPropagation()}><div className="modal-head"><div><div className="eyebrow">RESOURCE LIBRARY</div><h2>Add a resource</h2></div><button className="icon-button" onClick={onClose}><X size={18}/></button></div><label className="dropzone"><FileUp size={25}/><strong>{file?.name || "Choose a file to upload"}</strong><span>PDF, PPTX, TXT or Markdown · up to 20 MB</span><input type="file" accept=".pdf,.pptx,.txt,.md" onChange={e=>setFile(e.target.files?.[0]||null)}/></label><label className="field-label">Subject<input value={subject} onChange={e=>setSubject(e.target.value)} placeholder="Enter your subject (e.g. Computer Networks)" required maxLength={200}/></label><label className="field-label">Resource category<select value={resourceType} onChange={e=>setResourceType(e.target.value)}><option value="notes">Lecture notes</option><option value="tutorial">Tutorial</option><option value="assignment">Assignment</option><option value="pyq">Previous-year question paper (PYQ)</option></select></label>
  <label className="field-label">Visibility<select value={visibility} onChange={e=>setVisibility(e.target.value)}><option value="Private">Private</option><option value="Share with community">Share with community</option></select></label><div className="modal-note"><ShieldCheck size={15}/> {visibility==="Private"?"Only you can access this resource.":"This resource will be visible to your college community."}</div>{error&&<p className="form-error">{error}</p>}
  <button className="primary-button modal-submit" disabled={!file || isUploading} onClick={async()=>{setError("");try{await onUpload({file,subject,resourceType,visibility});onClose();}catch(e){setError(e.message);}}}>{isUploading?"Uploading and indexing...":"Upload and index resource"} <ArrowUpRight size={16}/></button>
  <p className="prototype-note">Files are uploaded to your local CampusMind backend and indexed for AI retrieval.</p></div></div>;
}

const API_BASE = import.meta.env.VITE_API_BASE || "";
const STUDENT_KEY = "campusmind-local-student";

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) throw new Error(data?.detail || data?.message || `Request failed (${response.status})`);
  return data;
}

function formatTime(value) {
  if (!value) return "09:00 AM";
  const [h,m] = value.split(":").map(Number);
  const suffix = h >= 12 ? "PM" : "AM";
  return `${String(h%12 || 12).padStart(2,"0")}:${String(m).padStart(2,"0")} ${suffix}`;
}
function mapSession(item) {
  return {
    id:item.id, time:formatTime(item.start_time), title:item.title,
    detail:`${item.subject} · ${item.session_type || "Study"}`,
    tag:item.session_type === "exam_revision" ? "Revision" : "Study",
    color:item.priority === "high" ? "amber" : "blue",
    done:item.status === "completed", duration:`${item.duration_minutes} min`,
    status:item.status, subject:item.subject, scheduled_date:item.scheduled_date
  };
}
function mapResource(item) {
  const ext=(item.filename.split(".").pop()||"PDF").toUpperCase();
  return {
    ...item, name:item.filename, type:ext, meta:`${item.resource_type} · ${item.topics?.length || 0} detected topics`,
    date:"Uploaded", color:ext==="PPTX"?"violet":item.resource_type==="pyq"?"amber":"blue"
  };
}

export default function App() {
  const [active,setActive]=useState("Overview");
  const [tasks,setTasks]=useState([]);
  const [resources,setResources]=useState([]);
  const [communityPosts,setCommunityPosts]=useState([]);
  const [progress,setProgress]=useState({minutes_studied:0,completed_sessions:0,upcoming_or_active_sessions:0,average_assessment_score:null,topics:[]});
  const [showUpload,setShowUpload]=useState(false);
  const [mobileOpen,setMobileOpen]=useState(false);
  const [connection,setConnection]=useState("connecting");
  const [error,setError]=useState("");
  const [isUploading,setIsUploading]=useState(false);
  const [isGenerating,setIsGenerating]=useState(false);
  const [agentMessage,setAgentMessage]=useState("");
  const [isAskingTutor,setIsAskingTutor]=useState(false);
  const [tutorResult,setTutorResult]=useState(null);
  const [isRevisingPlan,setIsRevisingPlan]=useState(false);
  const [planRevisionResult,setPlanRevisionResult]=useState(null);
  const [isCreatingPost,setIsCreatingPost]=useState(false);
  const [explainingId,setExplainingId]=useState(null);
  const [resourceExplanation,setResourceExplanation]=useState(null);
  const [selectedSubject,setSelectedSubject]=useState("Deep Learning for NLP");
  const [examDate,setExamDate]=useState("");
  const [availableMinutes,setAvailableMinutes]=useState(180);
  const studentKey=useMemo(()=> {
    const existing=localStorage.getItem("campusmind.studentKey");
    if(existing) return existing;
    localStorage.setItem("campusmind.studentKey",STUDENT_KEY);
    return STUDENT_KEY;
  },[]);

  const refreshSessions=async(subject="")=>{
    const query=new URLSearchParams({student_key:studentKey});
    if(subject) query.set("subject",subject);
    const data=await apiRequest(`/api/study-sessions?${query}`);
    setTasks(data.map(mapSession));
  };
  const refreshResources=async()=>{
    const data=await apiRequest(`/api/resources?owner_key=${encodeURIComponent(studentKey)}`);
    setResources(data.map(mapResource));
  };
  const refreshProgress=async(subject="")=>{
    const query=new URLSearchParams({student_key:studentKey});
    if(subject) query.set("subject",subject);
    const data=await apiRequest(`/api/progress/summary?${query}`);
    setProgress(data);
  };

  useEffect(()=>{
    let cancelled=false;
    (async()=>{
      try {
        await apiRequest("/health");
        if(cancelled) return;
        setConnection("connected");
        await Promise.all([
          refreshSessions().catch(()=>{}),
          refreshResources().catch(()=>{}),
          refreshProgress().catch(()=>{}),
          apiRequest(`/api/community/posts?college=${encodeURIComponent("CampusMind Demo")}`).then(d=>!cancelled&&setCommunityPosts(d.posts||[])).catch(()=>{}),
          apiRequest(`/api/profile/${encodeURIComponent(studentKey)}`).then(profile=>{
            if(cancelled) return;
            setAvailableMinutes(profile.daily_study_minutes || 180);
            const firstSubject=profile.subjects?.[0];
            if(firstSubject){setSelectedSubject(firstSubject.name);if(firstSubject.exam_date)setExamDate(firstSubject.exam_date);}
          }).catch(()=>{})
        ]);
      } catch(e) {
        if(!cancelled){setConnection("offline");setError(`Cannot reach CampusMind backend: ${e.message}. Start FastAPI on port 8000.`);}
      }
    })();
    return ()=>{cancelled=true;};
  },[]);

  const toggleTask=async id=>{
    const task=tasks.find(t=>t.id===id);
    if(!task) return;
    const status=task.done?"planned":"completed";
    try {
      await apiRequest(`/api/study-sessions/${id}?student_key=${encodeURIComponent(studentKey)}`,{
        method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status})
      });
      await Promise.all([refreshSessions(),refreshProgress()]);
      setError("");
    } catch(e){setError(e.message);}
  };

  const addSession=async title=>{
    const today=new Date().toISOString().slice(0,10);
    const data=await apiRequest("/api/study-sessions",{
      method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({student_key:studentKey,subject:selectedSubject,title,scheduled_date:today,start_time:"16:00",duration_minutes:30,session_type:"study",priority:"medium"})
    });
    await refreshSessions();
    return data;
  };

  const generatePlan=async(mode="auto")=>{
    if(!examDate){setError("Choose the exam date before generating a study plan.");return;}
    setIsGenerating(true);setError("");
    try {
      await apiRequest("/api/profile",{
        method:"PUT",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
          student_key:studentKey,college:"CampusMind Demo",department:"Computer Science",semester:"8",
          daily_study_minutes:availableMinutes,preferred_start:"09:00",preferred_end:"21:00",
          subjects:[{name:selectedSubject,exam_date:examDate,proficiency:"intermediate",weak_topics:[]}]
        })
      });
      const result=await apiRequest("/api/orchestrator/run",{
        method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({
          student_key:studentKey,college:"CampusMind Demo",department:"Computer Science",semester:"8",
          subject:selectedSubject,exam_date:examDate,available_minutes:availableMinutes,
          proficiency:"intermediate",weak_topics:[],mode
        })
      });
      await Promise.all([refreshSessions(selectedSubject),refreshProgress(selectedSubject)]);
      setAgentMessage(`All five agents ran successfully. ${result.summary.resources_found} resources analysed and ${result.persisted_schedule.length} study sessions saved. Planning mode: ${result.summary.planning_mode.replace("_"," ")}.`);
    } catch(e){setError(e.message);}
    finally{setIsGenerating(false);}
  };

  const askTutor=async question=>{
    setIsAskingTutor(true);setError("");setTutorResult(null);
    try{
      const result=await apiRequest("/api/agents/learning/ask",{
        method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({student_key:studentKey,subject:selectedSubject,question,mode:"detailed"})
      });
      setTutorResult(result);
    }catch(e){setError(e.message);}
    finally{setIsAskingTutor(false);}
  };

  const revisePlan=async request=>{
    setIsRevisingPlan(true);setError("");setPlanRevisionResult(null);
    try{
      const result=await apiRequest("/api/plans/revise",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({student_key:studentKey,subject:selectedSubject,request,exam_date:examDate||null,available_minutes:availableMinutes})});
      await refreshSessions(selectedSubject);setPlanRevisionResult(result);
    }catch(e){setError(e.message);}finally{setIsRevisingPlan(false);}
  };
  const createCommunityPost=async post=>{
    setIsCreatingPost(true);setError("");
    try{await apiRequest("/api/community/posts",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({college:"CampusMind Demo",department:"Computer Science",semester:"8",subject:post.subject,title:post.title,body:post.body,author_key:studentKey})});const data=await apiRequest(`/api/community/posts?college=${encodeURIComponent("CampusMind Demo")}`);setCommunityPosts(data.posts||[]);}
    catch(e){setError(e.message);throw e;}finally{setIsCreatingPost(false);}
  };
  const explainResource=async resource=>{
    setExplainingId(resource.id);setError("");setResourceExplanation(null);
    try{const result=await apiRequest("/api/agents/learning/explain",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({student_key:studentKey,resource_id:resource.id})});setResourceExplanation(result);}
    catch(e){setError(e.message);}finally{setExplainingId(null);}
  };

  const uploadResource=async({file,subject,resourceType,visibility})=>{
    setIsUploading(true);
    try{
      const form=new FormData();
      form.append("file",file);form.append("owner_key",studentKey);form.append("subject",subject);
      form.append("resource_type",resourceType);form.append("visibility",visibility==="Private"?"private":"public");
      const result=await apiRequest("/api/resources",{method:"POST",body:form});
      await refreshResources();
      setSelectedSubject(subject);
      if(resourceType === "notes"){
        setExplainingId(result.id);
        try{
          const lesson=await apiRequest("/api/agents/learning/explain",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({student_key:studentKey,resource_id:result.id})});
          setResourceExplanation(lesson);
          setActive("Resource library");
        }catch(explainError){setError(`Your notes were uploaded, but the lesson could not be generated: ${explainError.message}`);}
        finally{setExplainingId(null);}
      }
      return result;
    } finally {setIsUploading(false);}
  };

  const pages={
    "Overview": <Dashboard tasks={tasks} toggleTask={toggleTask} setActive={setActive} setShowUpload={setShowUpload} resources={resources}/>,
    "Study planner": <PlannerPage tasks={tasks} toggleTask={toggleTask} onAddSession={addSession} onGeneratePlan={generatePlan} isGenerating={isGenerating} examDate={examDate} setExamDate={setExamDate} availableMinutes={availableMinutes} setAvailableMinutes={setAvailableMinutes} selectedSubject={selectedSubject} setSelectedSubject={setSelectedSubject} agentMessage={agentMessage} onAskTutor={askTutor} isAskingTutor={isAskingTutor} tutorResult={tutorResult} onRevisePlan={revisePlan} isRevisingPlan={isRevisingPlan} planRevisionResult={planRevisionResult}/>,
    "My subjects": <SubjectsPage/>,
    "Resource library": <ResourcesPage setShowUpload={setShowUpload} resources={resources} onExplainResource={explainResource} explainingId={explainingId} explanation={resourceExplanation}/>,
    "Community": <CommunityPage posts={communityPosts} onCreatePost={createCommunityPost} isCreatingPost={isCreatingPost}/>,
    "Learning progress": <ProgressPage summary={progress}/>
  };
  return <div className="app-shell"><Sidebar active={active} setActive={setActive} mobileOpen={mobileOpen} setMobileOpen={setMobileOpen}/><main className="main-area"><Header title={active} setMobileOpen={setMobileOpen}/>
    {connection==="connected"&&<div className="backend-status"><i/> Backend connected · SQLite persistence active</div>}
    {error&&<div className="backend-error"><span>{error}</span><button onClick={()=>setError("")}><X size={14}/></button></div>}
    {pages[active]||pages.Overview}<footer className="app-footer"><span>© 2026 CampusMind</span><span>Made for better learning <span className="footer-heart">✦</span></span><span className="prototype-pill">{connection==="connected"?"BACKEND CONNECTED":"CONNECTING TO BACKEND"}</span></footer></main>
    {showUpload&&<UploadModal onClose={()=>setShowUpload(false)} onUpload={uploadResource} isUploading={isUploading}/>}
  </div>;
}
