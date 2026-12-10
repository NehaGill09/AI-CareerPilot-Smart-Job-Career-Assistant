"use client";

import { useEffect, useMemo, useState } from "react";
import { ArrowRight, BriefcaseBusiness, FileText, Gauge, Sparkles, Target, WandSparkles } from "lucide-react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
type Job = { id: string; title: string; company: string; location: string; type: string; description: string; skills: string[]; match_score?: number; matched_skills?: string[]; missing_skills?: string[] };
type Analysis = { score: number; skills_found: string[]; suggestions: string[]; summary: string; ai_review?: string | null; analysis_mode?: string };

export default function Home() {
  const [tab, setTab] = useState("Overview");
  const [resume, setResume] = useState("");
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [skills, setSkills] = useState("react, typescript, python, sql, communication");
  const [jobs, setJobs] = useState<Job[]>([]);
  const [matches, setMatches] = useState<Job[]>([]);
  const [role, setRole] = useState("Frontend Developer");
  const [letter, setLetter] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [apiOnline, setApiOnline] = useState(false);

  useEffect(() => {
    fetch(API + "/api/health").then(r => r.ok ? r.json() : Promise.reject()).then(() => setApiOnline(true)).catch(() => setApiOnline(false));
    fetch(API + "/api/jobs").then(r => r.json()).then(d => setJobs(d.jobs || [])).catch(() => setJobs([]));
  }, []);

  const skillList = useMemo(() => skills.split(",").map(s => s.trim()).filter(Boolean), [skills]);
  async function request<T>(path: string, body?: unknown): Promise<T> {
    const response = await fetch(API + path, { method: body ? "POST" : "GET", headers: { "Content-Type": "application/json" }, body: body ? JSON.stringify(body) : undefined });
    if (!response.ok) throw new Error("The API request failed. Check that the backend is running.");
    return response.json();
  }
  async function analyze() {
    setBusy(true); setNotice("");
    try { const data = await request<Analysis>("/api/analyze", { resume_text: resume }); setAnalysis(data); setNotice("CV analysis complete."); }
    catch (e) { setNotice(e instanceof Error ? e.message : "Could not analyze the CV."); }
    finally { setBusy(false); }
  }
  async function findMatches() {
    setBusy(true); setNotice("");
    try { const data = await request<{ matches: Job[] }>("/api/match", { skills: skillList, target_role: role }); setMatches(data.matches); setNotice("Your job matches are ready."); }
    catch (e) { setNotice(e instanceof Error ? e.message : "Could not load matches."); }
    finally { setBusy(false); }
  }
  async function createLetter() {
    setBusy(true); setNotice("");
    try { const data = await request<{ draft: string }>("/api/cover-letter", { full_name: "Your Name", role, company: "Hiring Company", skills: skillList, experience: "" }); setLetter(data.draft); setNotice("Draft generated. Personalize it before sending."); }
    catch (e) { setNotice(e instanceof Error ? e.message : "Could not create draft."); }
    finally { setBusy(false); }
  }

  return <main className="shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-icon"><WandSparkles size={21}/></div><span>career<span className="accent">pilot</span></span></div>
      <div className="workspace-label">WORKSPACE</div>
      {["Overview", "CV Analyzer", "Job Matches", "Cover Letter", "Interview Prep"].map((item, i) => <button key={item} className={"nav-item " + (tab === item ? "active" : "")} onClick={() => setTab(item)}><span>{[<Gauge size={18}/>,<FileText size={18}/>,<Target size={18}/>,<WandSparkles size={18}/>,<BriefcaseBusiness size={18}/>][i]}</span>{item}</button>)}
      <div className="sidebar-bottom"><div className="avatar">CP</div><div><b>Career workspace</b><small>Personal dashboard</small></div></div>
    </aside>
    <section className="main-area">
      <header className="topbar"><div><span className="eyebrow">YOUR CAREER, IN FOCUS</span><h1>{tab}</h1></div><div className="status"><i className={apiOnline ? "online" : ""}/>{apiOnline ? "API connected" : "API offline"}</div><a className="account-link" href="/account">Account &amp; tracker <ArrowRight size={14}/></a></header>
      {notice && <div className="notice">{notice}</div>}
      {tab === "Overview" && <><div className="welcome"><div><span className="eyebrow light">YOUR NEXT CHAPTER STARTS HERE</span><h2>Make your next move<br/>your best move.</h2><p>Turn your experience into a clear plan for what comes next.</p><button className="primary" onClick={() => setTab("CV Analyzer")}>Analyze my CV <ArrowRight size={17}/></button></div><div className="hero-art"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><div className="hero-core"><Sparkles size={36}/></div><div className="float-card"><b>Career momentum</b><span>One step at a time</span></div></div></div>
      <div className="section-heading"><div><span className="eyebrow">YOUR TOOLKIT</span><h2>Build a stronger career profile</h2></div></div><div className="tool-grid">
        <button className="tool-card" onClick={() => setTab("CV Analyzer")}><div className="tool-icon purple"><FileText/></div><h3>CV Analyzer</h3><p>Find strengths and gaps in your resume.</p><span>Explore tool <ArrowRight size={15}/></span></button>
        <button className="tool-card" onClick={() => setTab("Job Matches")}><div className="tool-icon blue"><Target/></div><h3>Job matching</h3><p>See roles that align with your skills.</p><span>Explore tool <ArrowRight size={15}/></span></button>
        <button className="tool-card" onClick={() => setTab("Cover Letter")}><div className="tool-icon orange"><WandSparkles/></div><h3>Cover letter studio</h3><p>Create a first draft tailored to a role.</p><span>Explore tool <ArrowRight size={15}/></span></button>
      </div><div className="section-heading"><div><span className="eyebrow">DISCOVER</span><h2>Explore sample opportunities</h2></div><button className="text-button" onClick={() => setTab("Job Matches")}>View all <ArrowRight size={15}/></button></div><div className="job-grid">{jobs.slice(0,3).map(job => <JobCard key={job.id} job={job}/>)}</div></>}
      {tab === "CV Analyzer" && <div className="panel"><span className="eyebrow">RESUME INTELLIGENCE</span><h2>See your CV with fresh eyes.</h2><p className="muted">Paste your resume text below. The starter analyzer checks common sections and skill keywords; it does not make hiring decisions.</p><textarea value={resume} onChange={e => setResume(e.target.value)} placeholder="Paste your CV text here..." rows={12}/><button className="primary" disabled={busy || resume.trim().length < 40} onClick={analyze}>{busy ? "Analyzing..." : "Analyze my CV"} <ArrowRight size={16}/></button>{analysis && <div className="analysis-result"><div className="score"><strong>{analysis.score}</strong><span>/100</span><small>Profile completeness</small></div><div><h3>{analysis.summary}</h3><b>Skills detected</b><div className="chips">{analysis.skills_found.map(s => <span key={s}>{s}</span>)}</div><b>Suggestions</b><ul>{analysis.suggestions.map(s => <li key={s}>{s}</li>)}</ul>{analysis.ai_review && <div className="ai-review"><b>AI coach feedback</b><p>{analysis.ai_review}</p></div>}</div></div>}</div>}
      {tab === "Job Matches" && <div className="panel"><span className="eyebrow">SKILL-BASED DISCOVERY</span><h2>Find roles that fit your strengths.</h2><label>Target role<input value={role} onChange={e => setRole(e.target.value)}/></label><label>Your skills (comma separated)<textarea rows={3} value={skills} onChange={e => setSkills(e.target.value)}/></label><button className="primary" disabled={busy} onClick={findMatches}>{busy ? "Matching..." : "Find my matches"} <ArrowRight size={16}/></button><div className="results">{matches.map(job => <JobCard key={job.id} job={job}/>)}</div></div>}
      {tab === "Cover Letter" && <div className="panel"><span className="eyebrow">WRITING STUDIO</span><h2>Start with a stronger first draft.</h2><label>Target role<input value={role} onChange={e => setRole(e.target.value)}/></label><label>Skills to highlight<input value={skills} onChange={e => setSkills(e.target.value)}/></label><button className="primary" disabled={busy} onClick={createLetter}>{busy ? "Creating..." : "Generate cover letter"} <ArrowRight size={16}/></button><textarea rows={12} value={letter} onChange={e => setLetter(e.target.value)} placeholder="Your editable cover letter will appear here..."/></div>}
      {tab === "Interview Prep" && <InterviewPrep />}
    </section>
  </main>;
}

function JobCard({ job }: { job: Job }) {
  return <article className="job-card"><div className="company-mark">{job.company.slice(0,1)}</div><div className="job-content"><div className="job-top"><div><h3>{job.title}</h3><p>{job.company} · {job.location}</p></div>{job.match_score !== undefined && <strong className="match">{job.match_score}% match</strong>}</div><p className="job-description">{job.description}</p><div className="chips">{(job.matched_skills || job.skills).slice(0,5).map(s => <span key={s}>{s}</span>)}</div>{job.missing_skills && job.missing_skills.length > 0 && <small className="missing">Could strengthen: {job.missing_skills.slice(0,4).join(", ")}</small>}</div></article>;
}

function InterviewPrep() {
  const [role, setRole] = useState("Frontend Developer");
  const [questions, setQuestions] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  async function generate() {
    setBusy(true);
    try { const r = await fetch(API + "/api/interview/" + encodeURIComponent(role)); const d = await r.json(); setQuestions(d.questions || []); }
    catch { setQuestions(["Tell me about a project you are proud of.", "How do you approach solving unfamiliar problems?"]); }
    finally { setBusy(false); }
  }
  return <div className="panel"><span className="eyebrow">PRACTICE WITH PURPOSE</span><h2>Walk into your next interview prepared.</h2><label>Role you are preparing for<input value={role} onChange={e => setRole(e.target.value)}/></label><button className="primary" onClick={generate} disabled={busy}>{busy ? "Preparing..." : "Generate practice questions"} <ArrowRight size={16}/></button>{questions.map((q,i) => <div className="question" key={q}><span>0{i+1}</span><b>{q}</b></div>)}</div>;
}
