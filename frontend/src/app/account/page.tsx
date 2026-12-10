"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
type User = { id: number; email: string; full_name: string };
type SavedJob = { id: number; job_id: string; title: string; company: string; location: string };
type Application = { id: number; job_title: string; company: string; status: string; notes: string; applied_on: string };

export default function AccountPage() {
  const [token, setToken] = useState("");
  const [user, setUser] = useState<User | null>(null);
  const [mode, setMode] = useState<"login" | "register">("register");
  const [email, setEmail] = useState("");
  const [name, setName] = useState("");
  const [password, setPassword] = useState("");
  const [resume, setResume] = useState("");
  const [saved, setSaved] = useState<SavedJob[]>([]);
  const [applications, setApplications] = useState<Application[]>([]);
  const [jobTitle, setJobTitle] = useState("");
  const [company, setCompany] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  async function api<T>(path: string, method = "GET", body?: unknown, auth = token): Promise<T> {
    const response = await fetch(API + path, {
      method,
      headers: { "Content-Type": "application/json", ...(auth ? { Authorization: "Bearer " + auth } : {}) },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
    const data = response.status === 204 ? null : await response.json();
    if (!response.ok) throw new Error(data?.detail || "The request could not be completed.");
    return data as T;
  }

  async function refresh(accessToken = token) {
    const [me, profile, savedJobs, apps] = await Promise.all([
      api<{ user: User }>("/api/auth/me", "GET", undefined, accessToken),
      api<{ resume_text: string }>("/api/profile", "GET", undefined, accessToken),
      api<{ saved_jobs: SavedJob[] }>("/api/saved-jobs", "GET", undefined, accessToken),
      api<{ applications: Application[] }>("/api/applications", "GET", undefined, accessToken),
    ]);
    setUser(me.user); setResume(profile.resume_text); setSaved(savedJobs.saved_jobs); setApplications(apps.applications);
  }

  useEffect(() => {
    const existing = window.localStorage.getItem("careerpilot_token");
    if (existing) {
      setToken(existing);
      refresh(existing).catch(() => { window.localStorage.removeItem("careerpilot_token"); setToken(""); });
    }
  }, []);

  async function authenticate(e: FormEvent) {
    e.preventDefault(); setBusy(true); setNotice("");
    try {
      const result = await api<{ access_token: string; user: User }>(
        mode === "register" ? "/api/auth/register" : "/api/auth/login",
        "POST",
        mode === "register" ? { email, full_name: name, password } : { email, password },
        "",
      );
      window.localStorage.setItem("careerpilot_token", result.access_token);
      setToken(result.access_token); setUser(result.user);
      await refresh(result.access_token);
      setNotice("You are signed in. Your workspace is ready.");
      setPassword("");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Sign in failed."); }
    finally { setBusy(false); }
  }

  async function saveResume() {
    try { await api("/api/profile", "PUT", { resume_text: resume }); setNotice("Resume profile saved."); }
    catch (error) { setNotice(error instanceof Error ? error.message : "Could not save profile."); }
  }

  async function addSavedJob(e: FormEvent) {
    e.preventDefault();
    try {
      await api("/api/saved-jobs", "POST", { job_id: "manual-" + Date.now(), job_title: jobTitle, company, location: "" });
      setJobTitle(""); setCompany(""); await refresh(); setNotice("Job saved to your list.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Could not save job."); }
  }

  async function addApplication(e: FormEvent) {
    e.preventDefault();
    try {
      await api("/api/applications", "POST", { job_title: jobTitle, company, status: "Interested", notes: "" });
      setJobTitle(""); setCompany(""); await refresh(); setNotice("Application added to your tracker.");
    } catch (error) { setNotice(error instanceof Error ? error.message : "Could not add application."); }
  }

  async function updateStatus(item: Application, status: string) {
    try { await api("/api/applications/" + item.id, "PATCH", { job_title: item.job_title, company: item.company, status, notes: item.notes }); await refresh(); }
    catch (error) { setNotice(error instanceof Error ? error.message : "Could not update application."); }
  }

  async function removeSaved(id: number) {
    try { await api("/api/saved-jobs/" + id, "DELETE"); await refresh(); }
    catch (error) { setNotice(error instanceof Error ? error.message : "Could not remove saved job."); }
  }

  async function removeApplication(id: number) {
    try { await api("/api/applications/" + id, "DELETE"); await refresh(); }
    catch (error) { setNotice(error instanceof Error ? error.message : "Could not remove application."); }
  }

  function signOut() {
    window.localStorage.removeItem("careerpilot_token"); setToken(""); setUser(null); setSaved([]); setApplications([]); setResume(""); setNotice("You have signed out.");
  }

  return <main className="account-shell">
    <header className="account-header"><Link href="/" className="account-brand">← CareerPilot</Link>{user && <button className="secondary" onClick={signOut}>Sign out</button>}</header>
    {notice && <div className="notice account-notice">{notice}</div>}
    {!user ? <section className="account-auth">
      <span className="eyebrow">YOUR CAREER WORKSPACE</span><h1>{mode === "register" ? "Create your account" : "Welcome back"}</h1>
      <p className="muted">Save your career profile, keep useful roles, and track applications across sessions.</p>
      <form onSubmit={authenticate}>
        {mode === "register" && <label>Full name<input required value={name} onChange={e => setName(e.target.value)} maxLength={120}/></label>}
        <label>Email<input type="email" required value={email} onChange={e => setEmail(e.target.value)}/></label>
        <label>Password<input type="password" required minLength={mode === "register" ? 10 : 1} value={password} onChange={e => setPassword(e.target.value)} autoComplete={mode === "register" ? "new-password" : "current-password"}/></label>
        {mode === "register" && <small className="muted">Use at least 10 characters.</small>}
        <button className="primary" disabled={busy}>{busy ? "Please wait..." : mode === "register" ? "Create account" : "Sign in"}</button>
      </form>
      <button className="text-button" onClick={() => setMode(mode === "register" ? "login" : "register")}>{mode === "register" ? "Already registered? Sign in" : "New to CareerPilot? Create an account"}</button>
    </section> : <>
      <section className="account-welcome"><span className="eyebrow light">PERSONAL CAREER WORKSPACE</span><h1>Hello, {user.full_name}</h1><p>Your saved information is linked to {user.email}.</p></section>
      <div className="account-grid">
        <section className="account-card"><h2>Career profile</h2><p className="muted">Keep your resume text in your private account so you can reuse it later.</p><textarea rows={8} value={resume} onChange={e => setResume(e.target.value)} placeholder="Paste or update your resume text..."/><button className="primary" onClick={saveResume}>Save profile</button></section>
        <section className="account-card"><h2>Save a job</h2><p className="muted">Keep a role you want to revisit.</p><form onSubmit={addSavedJob}><label>Job title<input required value={jobTitle} onChange={e => setJobTitle(e.target.value)} placeholder="e.g. Frontend Developer"/></label><label>Company<input required value={company} onChange={e => setCompany(e.target.value)} placeholder="e.g. Example Labs"/></label><button className="primary">Save job</button></form></section>
        <section className="account-card"><h2>Application tracker</h2><p className="muted">Add a role and update its status as you progress.</p><form onSubmit={addApplication}><label>Job title<input required value={jobTitle} onChange={e => setJobTitle(e.target.value)} placeholder="e.g. Data Analyst"/></label><label>Company<input required value={company} onChange={e => setCompany(e.target.value)} placeholder="e.g. Example Co"/></label><button className="primary">Add application</button></form></section>
      </div>
      <section className="account-card account-list"><h2>Saved jobs <span>{saved.length}</span></h2>{saved.length === 0 ? <p className="muted">No saved jobs yet.</p> : saved.map(item => <div className="account-row" key={item.id}><div><b>{item.title}</b><small>{item.company}{item.location ? " · " + item.location : ""}</small></div><button className="danger-link" onClick={() => removeSaved(item.id)}>Remove</button></div>)}</section>
      <section className="account-card account-list"><h2>Applications <span>{applications.length}</span></h2>{applications.length === 0 ? <p className="muted">No applications tracked yet.</p> : applications.map(item => <div className="account-row" key={item.id}><div><b>{item.job_title}</b><small>{item.company} · Added {new Date(item.applied_on).toLocaleDateString()}</small></div><select value={item.status} onChange={e => updateStatus(item, e.target.value)}><option>Interested</option><option>Applied</option><option>Interviewing</option><option>Offer</option><option>Rejected</option></select><button className="danger-link" onClick={() => removeApplication(item.id)}>Delete</button></div>)}</section>
    </>}
  </main>;
}
