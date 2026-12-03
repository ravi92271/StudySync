import { Logo } from "./components/Logo";
import { Container } from "./components/Container";
import { Upload } from "lucide-react";
import Link from "next/link";

const steps = [
  {
    n: "01",
    title: "Upload anything",
    body: "Notes, PDFs, slides and documents. We standardize every format into clean markdown behind the scenes.",
  },
  {
    n: "02",
    title: "AI builds your materials",
    body: "Our model reads your parsed notes and writes summaries, study guides and practice quizzes for each class.",
  },
  {
    n: "03",
    title: "Study in one place",
    body: "Organize by class and review everything without switching platforms.",
  },
];

const features = [
  {
    title: "Smart summaries",
    body: "Condense long lectures and readings into the points that matter.",
  },
  {
    title: "Study guides",
    body: "Organized, complete guides built from your own class materials.",
  },
  {
    title: "Practice quizzes",
    body: "Test yourself on exactly what your course covers.",
  },
  {
    title: "Any file format",
    body: "No reformatting needed. Upload it as it is and we handle the rest.",
  },
];

export default function Home() {
  return (
    <main className="text-ink">
      {/* Header + hero */}
      <Container>
        <header className="flex flex-row items-center justify-between py-6">
          <div className="flex items-center gap-2.5 font-display text-2xl font-bold">
            <Logo />
            StudySync
          </div>
          <nav className="flex items-center gap-7 text-[15px] font-medium">
            <Link href="#features" className="hover:text-brand">Features</Link>
            <Link href="#how" className="hover:text-brand">How it works</Link>
            <Link href="#accuracy" className="hover:text-brand">Accuracy</Link>
          </nav>
        </header>

        <section className="grid items-center gap-14 py-10 md:grid-cols-2">
          <div className="flex flex-col items-start gap-6">
            <span className="rounded-full bg-brand-tint px-3 py-1.5 text-sm font-semibold text-brand-dark">
              AI-powered study workspace
            </span>
            <h1 className="font-display text-5xl font-bold leading-tight tracking-tight lg:text-6xl">
              Messy notes in. Clear study materials out.
            </h1>
            <p className="max-w-lg text-lg text-ink-body">
              Upload your notes, PDFs, slides and documents. StudySync turns
              them into summaries, study guides and practice quizzes, all in one
              place.
            </p>
            <div className="flex flex-row flex-wrap gap-4">
              <Link
                href="#upload"
                className="rounded-xl bg-brand px-7 py-4 font-semibold text-white hover:bg-brand-dark"
              >
                Upload your notes
              </Link>
              <Link
                href="#how"
                className="rounded-xl border-2 border-surface-line bg-white px-6 py-3.5 font-semibold hover:border-brand"
              >
                See how it works
              </Link>
            </div>
          </div>

          {/* Right column: upload + quiz preview */}
          <div
            id="upload"
            className="flex flex-col gap-4 rounded-2xl border border-surface-border bg-white p-6 shadow-xl"
          >
            <div className="flex flex-col items-center gap-2 rounded-2xl border-2 border-dashed border-brand-dashed bg-brand-wash p-6 text-center">
              <Upload className="size-7 text-brand" />
              <p className="font-display font-bold">Drop files here</p>
              <p className="text-sm text-ink-muted">
                PDF, slides, Word docs, plain notes
              </p>
            </div>

            <div className="flex justify-between gap-3 px-1 text-sm">
              <span className="font-medium">Bio101_Lecture4.pdf</span>
              <span className="font-semibold text-success">
                Converted to markdown
              </span>
            </div>

            <div className="rounded-2xl bg-surface p-5">
              <p className="mb-2 text-xs font-semibold tracking-widest text-brand">
                PRACTICE QUIZ · QUESTION 1
              </p>
              <p className="mb-3 font-semibold leading-snug">
                Where does the light-dependent stage of photosynthesis take
                place?
              </p>
              <div className="grid gap-2 text-sm">
                <div className="rounded-lg border border-surface-line bg-white px-3.5 py-2.5">
                  Stroma
                </div>
                <div className="rounded-lg border-2 border-success bg-success-tint px-3.5 py-2.5 font-semibold text-success-dark">
                  Thylakoid membrane
                </div>
                <div className="rounded-lg border border-surface-line bg-white px-3.5 py-2.5">
                  Mitochondrial matrix
                </div>
              </div>
            </div>
          </div>
        </section>
      </Container>

      {/* How it works: full-width dark band, centered inner content */}
      <section id="how" className="bg-ink py-18 text-white">
        <Container>
          <h2 className="mb-10 font-display text-4xl font-bold tracking-tight">
            From upload to exam-ready in three steps
          </h2>
          <div className="grid gap-6 md:grid-cols-3">
            {steps.map((s) => (
              <div key={s.n} className="rounded-2xl bg-ink-card p-7">
                <div className="font-display text-4xl font-bold text-brand-light">
                  {s.n}
                </div>
                <h3 className="mb-2 mt-2 text-xl font-semibold">{s.title}</h3>
                <p className="leading-relaxed text-ink-soft">{s.body}</p>
              </div>
            ))}
          </div>
        </Container>
      </section>

      {/* Features */}
      <Container>
        <section id="features" className="py-20">
          <h2 className="mb-3 font-display text-4xl font-bold tracking-tight">
            Everything you need to study, nothing to juggle
          </h2>
          <p className="mb-10 max-w-2xl text-lg text-ink-body">
            Unlike traditional note-taking apps, StudySync keeps your materials
            and your studying together.
          </p>
          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {features.map((f) => (
              <div
                key={f.title}
                className="rounded-2xl border border-surface-border bg-white p-6"
              >
                <h3 className="mb-2 text-lg font-semibold">{f.title}</h3>
                <p className="leading-relaxed text-ink-body">{f.body}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Accuracy */}
        <section
          id="accuracy"
          className="mb-20 grid items-center gap-8 rounded-3xl bg-brand-tint p-12 md:grid-cols-2"
        >
          <div>
            <h2 className="mb-3.5 font-display text-3xl font-bold">
              Quizzes you can trust
            </h2>
            <p className="text-[17px] leading-relaxed text-ink-body">
              We check generated quizzes against your original notes to confirm
              they reflect your course material, and we use student feedback to
              keep improving.
            </p>
          </div>
          <div className="grid gap-3 font-semibold">
            <div className="rounded-xl bg-white px-4.5 py-4">
              Compared against your original notes
            </div>
            <div className="rounded-xl bg-white px-4.5 py-4">
              Reviewed with real user feedback
            </div>
          </div>
        </section>
      </Container>

      {/* Footer */}
      <footer className="border-t border-surface-line py-8 text-center text-sm text-ink-muted">
        StudySync · Built by students, for students
      </footer>
    </main>
  );
}