"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Container } from "../components/Container";
import { Logo } from "../components/Logo";

const api = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

type Question = {
  question: string;
  choices: string[];
  correct_index: number;
  explanation: string;
  source_excerpt: string;
};

type Materials = {
  summary: string;
  study_guide: string;
  quiz: Question[];
};

type Document = {
  id: number;
  filename: string;
  class_name: string;
  markdown: string;
  materials?: Materials | null;
};

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${api}${path}`, init);
  } catch {
    throw new Error("Cannot reach the API. Start the backend and try again.");
  }
  if (!response.ok) {
    let message = `Request failed (${response.status}).`;
    try {
      const body = await response.json();
      if (typeof body.detail === "string") message = body.detail;
    } catch {
      // Keep the HTTP status when the server does not return JSON.
    }
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export default function Workspace() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [className, setClassName] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState<"upload" | "generate" | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [tab, setTab] = useState<"notes" | "summary" | "guide" | "quiz">("notes");
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    let active = true;
    request<Document[]>("/documents")
      .then((data) => {
        if (!active) return;
        setDocuments(data);
        setSelectedId(data[0]?.id ?? null);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof Error ? err.message : "Could not load documents.");
      })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const selected = documents.find((doc) => doc.id === selectedId);
  const classes = [...new Set(documents.map((doc) => doc.class_name))];

  async function upload(event: React.SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || !className.trim()) return;
    const formElement = event.currentTarget;
    setBusy("upload");
    setError("");
    const form = new FormData();
    form.append("file", file);
    form.append("class_name", className.trim());
    try {
      const doc = await request<Document>("/documents", { method: "POST", body: form });
      setDocuments((current) => [doc, ...current.filter((item) => item.id !== doc.id)]);
      setSelectedId(doc.id);
      setTab("notes");
      setAnswers({});
      setSubmitted(false);
      setFile(null);
      formElement.reset();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setBusy(null);
    }
  }

  async function generate() {
    if (!selected) return;
    setBusy("generate");
    setError("");
    try {
      const materials = await request<Materials>(`/documents/${selected.id}/generate`, {
        method: "POST",
      });
      setDocuments((current) =>
        current.map((doc) => doc.id === selected.id ? { ...doc, materials } : doc),
      );
      setTab("summary");
      setAnswers({});
      setSubmitted(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Generation failed.");
    } finally {
      setBusy(null);
    }
  }

  function selectDocument(id: number) {
    setSelectedId(id);
    setTab("notes");
    setAnswers({});
    setSubmitted(false);
    setError("");
  }

  const button = "rounded-xl bg-brand px-5 py-3 font-semibold text-white hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-50";
  const input = "w-full rounded-xl border border-surface-line bg-white px-4 py-3 outline-none focus:border-brand";

  return (
    <main className="min-h-screen pb-16">
      <header className="border-b border-surface-border bg-white">
        <Container className="flex items-center justify-between py-5">
          <Link href="/" className="flex items-center gap-2 font-display text-xl font-bold"><Logo /> StudySync</Link>
          <span className="text-sm text-ink-muted">Study workspace</span>
        </Container>
      </header>
      <Container>
        <div className="py-10">
          <h1 className="font-display text-4xl font-bold">Your study workspace</h1>
          <p className="mt-2 text-ink-body">Upload class materials, review extracted notes, and practice what you learned.</p>
        </div>
        {error && <div role="alert" className="mb-6 rounded-xl border border-red-200 bg-red-50 p-4 text-red-800">{error}</div>}
        <div className="grid gap-6 lg:grid-cols-[320px_minmax(0,1fr)]">
          <aside className="space-y-6">
            <form onSubmit={upload} className="space-y-4 rounded-2xl border border-surface-border bg-white p-6 shadow-sm">
              <h2 className="font-display text-xl font-bold">Add course material</h2>
              <label className="block text-sm font-semibold" htmlFor="class-name">Class</label>
              <input id="class-name" className={input} list="classes" value={className} onChange={(event) => setClassName(event.target.value)} placeholder="e.g. CS410" required />
              <datalist id="classes">{classes.map((name) => <option key={name} value={name} />)}</datalist>
              <label className="block text-sm font-semibold" htmlFor="study-file">File</label>
              <input id="study-file" className="block w-full text-sm file:mr-3 file:rounded-lg file:border-0 file:bg-brand-tint file:px-3 file:py-2 file:font-semibold file:text-brand-dark" type="file" accept=".txt,.md,.pdf,.docx" onChange={(event) => setFile(event.target.files?.[0] ?? null)} required />
              <p className="text-xs text-ink-muted">TXT, Markdown, PDF, or Word</p>
              <button className={`${button} w-full`} type="submit" disabled={busy !== null || !file || !className.trim()}>{busy === "upload" ? "Uploading…" : "Upload and extract notes"}</button>
            </form>
            <section className="rounded-2xl border border-surface-border bg-white p-6 shadow-sm">
              <h2 className="mb-4 font-display text-xl font-bold">Documents</h2>
              {loading ? <p className="text-sm text-ink-muted">Loading…</p> : documents.length === 0 ? <p className="text-sm text-ink-muted">No documents yet. Upload one to get started.</p> : (
                <ul className="space-y-2">
                  {documents.map((doc) => <li key={doc.id}><button type="button" onClick={() => selectDocument(doc.id)} className={`w-full rounded-xl px-4 py-3 text-left ${selectedId === doc.id ? "bg-brand-tint text-brand-dark" : "hover:bg-surface"}`}>
                    <span className="block truncate font-semibold">{doc.filename}</span><span className="text-xs text-ink-muted">{doc.class_name}</span>
                  </button></li>)}
                </ul>
              )}
            </section>
          </aside>
          <section className="min-h-120 rounded-2xl border border-surface-border bg-white p-6 shadow-sm md:p-8">
            {!selected ? <div className="flex h-full min-h-80 items-center justify-center text-center text-ink-muted">Select a document to see your study materials.</div> : <>
              <div className="flex flex-wrap items-start justify-between gap-4 border-b border-surface-line pb-6">
                <div className="min-w-0"><p className="text-sm font-semibold text-brand">{selected.class_name}</p><h2 className="break-all font-display text-2xl font-bold">{selected.filename}</h2></div>
                <button type="button" className={button} onClick={generate} disabled={busy !== null || !selected.markdown}>{busy === "generate" ? "Generating…" : selected.materials ? "Regenerate materials" : "Generate study materials"}</button>
              </div>
              <div role="tablist" aria-label="Study materials" className="my-6 flex flex-wrap gap-2">
                {(["notes", "summary", "guide", "quiz"] as const).map((name) => <button key={name} type="button" role="tab" aria-selected={tab === name} onClick={() => setTab(name)} className={`rounded-lg px-4 py-2 text-sm font-semibold capitalize ${tab === name ? "bg-brand text-white" : "bg-surface text-ink-body hover:bg-brand-tint"}`}>{name === "guide" ? "Study guide" : name === "notes" ? "Extracted notes" : name}</button>)}
              </div>
              {tab === "notes" && <div><h3 className="mb-3 font-display text-xl font-bold">Extracted notes</h3><div className="max-h-150 overflow-auto whitespace-pre-wrap break-words rounded-xl bg-surface p-5 text-sm leading-relaxed">{selected.markdown || "No readable text was extracted from this file."}</div></div>}
              {(tab === "summary" || tab === "guide") && (selected.materials ? <div><h3 className="mb-3 font-display text-xl font-bold">{tab === "summary" ? "Summary" : "Study guide"}</h3><div className="whitespace-pre-wrap break-words leading-relaxed text-ink-body">{tab === "summary" ? selected.materials.summary : selected.materials.study_guide}</div></div> : <p className="rounded-xl bg-surface p-5 text-ink-muted">Generate study materials to view this section.</p>)}
              {tab === "quiz" && (!selected.materials ? <p className="rounded-xl bg-surface p-5 text-ink-muted">Generate study materials to take a quiz.</p> : selected.materials.quiz.length === 0 ? <p className="text-ink-muted">No questions were generated for this document.</p> : <div className="space-y-8">
                <div className="flex items-center justify-between"><h3 className="font-display text-xl font-bold">Practice quiz</h3>{submitted && <span className="font-semibold text-brand">Score: {selected.materials.quiz.filter((q, i) => answers[i] === q.correct_index).length}/{selected.materials.quiz.length}</span>}</div>
                {selected.materials.quiz.map((q, i) => <div key={i} className="rounded-xl border border-surface-border p-5"><p className="mb-4 font-semibold">{i + 1}. {q.question}</p><div className="space-y-2">{q.choices.map((choice, j) => <label key={j} className={`flex cursor-pointer gap-3 rounded-lg border p-3 ${submitted && j === q.correct_index ? "border-success bg-success-tint" : submitted && answers[i] === j ? "border-red-300 bg-red-50" : "border-surface-line hover:bg-surface"}`}><input type="radio" name={`question-${i}`} checked={answers[i] === j} disabled={submitted} onChange={() => setAnswers((current) => ({ ...current, [i]: j }))} />{choice}</label>)}</div>{submitted && <div className="mt-4 space-y-2 text-sm"><p><strong>Explanation:</strong> {q.explanation}</p><p className="rounded-lg bg-surface p-3"><strong>From your notes:</strong> {q.source_excerpt}</p></div>}</div>)}
                <button type="button" className={button} onClick={() => { if (submitted) { setAnswers({}); setSubmitted(false); } else setSubmitted(true); }} disabled={!submitted && Object.keys(answers).length !== selected.materials.quiz.length}>{submitted ? "Try again" : "Check answers"}</button>
              </div>)}
            </>}
          </section>
        </div>
      </Container>
    </main>
  );
}
