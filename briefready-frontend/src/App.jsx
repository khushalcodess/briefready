import { useState } from "react";
import { analyze } from "./api/client";
import InputPanel from "./components/InputPanel";
import OriginalText from "./components/OriginalText";
import ReviewItems from "./components/ReviewItems";
import ReadinessPanel from "./components/ReadinessPanel";
import VagueTerms from "./components/VagueTerms";
import BriefEditor from "./components/BriefEditor";
import Checklist from "./components/Checklist";
import Questions from "./components/Questions";
import ReplyPanel from "./components/ReplyPanel";
import Warnings from "./components/Warnings";
import ThemeToggle from "./components/ThemeToggle";
import "./App.css";

const STEPS = [
  { n: "1", t: "Paste", d: "Paste one vague client request." },
  { n: "2", t: "Review", d: "See what is Confirmed, Unclear or Missing, with exact quotes." },
  { n: "3", t: "Copy", d: "Edit the draft brief and copy the client questions." },
];

export default function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [brief, setBrief] = useState([]);
  const [checklist, setChecklist] = useState([]);
  const [runId, setRunId] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [filter, setFilter] = useState("All");
  const [activeId, setActiveId] = useState(null);

  async function onAnalyse() {
    if (loading) return;
    setLoading(true);
    setError("");
    try {
      const data = await analyze(text);
      setResult(data);
      setBrief(data.brief || []);
      setChecklist(data.checklist || []);
      setFilter("All");
      setActiveId(null);
      setRunId((n) => n + 1);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  function applyUpdates(updates) {
    const titleOf = (key) => brief.find((s) => s.key === key)?.title;
    setBrief((b) =>
      b.map((s) => {
        const u = updates.find((x) => x.key === s.key);
        return u ? { ...s, value: u.value, status: "confirmed", quotes: [u.quote], fromReply: true } : s;
      })
    );
    setChecklist((c) =>
      c.map((item) => {
        const u = updates.find((x) => {
          const t = titleOf(x.key);
          return t && String(item.text).startsWith(`${t}:`);
        });
        return u
          ? { ...item, text: `${titleOf(u.key)}: ${u.value}`, status: "confirmed", quote: u.quote }
          : item;
      })
    );
    setTimeout(() => document.getElementById("brief")?.scrollIntoView({ behavior: "smooth", block: "start" }), 50);
  }

  const s = result?.summary;

  return (
    <>
      <header className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            <span className="logo">B</span>
            <span>BriefReady</span>
          </div>
          <ThemeToggle />
        </div>
      </header>

      <main className="container">
        <section className="hero">
          <span className="badge">Project brief review</span>
          <h1>Turn a vague client request into a clear brief</h1>
          <p>
            BriefReady separates what is confirmed from what is unclear or missing, quotes the
            client's exact words, and never treats an assumption as a fact.
          </p>
        </section>

        <InputPanel text={text} setText={setText} onAnalyse={onAnalyse} loading={loading} />
        {error && <p className="error">{error}</p>}

        {!result && !loading && (
          <section className="steps">
            {STEPS.map((x) => (
              <div className="step" key={x.n}>
                <span className="num">{x.n}</span>
                <div>
                  <strong>{x.t}</strong>
                  <p>{x.d}</p>
                </div>
              </div>
            ))}
          </section>
        )}

        {result && (
          <>
            <Warnings warnings={result.warnings} mode={result.mode} />

            {s && (
              <section className="stats">
                {[["Confirmed", s.confirmed], ["Unclear", s.unclear], ["Missing", s.missing]].map(([label, n]) => (
                  <div
                    key={label}
                    role="button"
                    tabIndex={0}
                    className={`stat ${label.toLowerCase()} ${filter === label ? "on" : ""}`}
                    onClick={() => setFilter(label)}
                    onKeyDown={(e) => e.key === "Enter" && setFilter(label)}
                    title={`Show only ${label} points`}
                  >
                    <b>{n}</b>
                    <span>{label}</span>
                  </div>
                ))}
              </section>
            )}

            <ReadinessPanel items={result.items} />

            <div className="workspace">
              <div className="col">
                <OriginalText
                  text={result.original_text}
                  items={result.items}
                  vagueTerms={result.vague_terms}
                  activeId={activeId}
                />
                <VagueTerms terms={result.vague_terms} />
              </div>
              <div className="col">
                <ReviewItems
                  items={result.items}
                  filter={filter}
                  setFilter={setFilter}
                  activeId={activeId}
                  setActiveId={setActiveId}
                />
              </div>
            </div>

            <BriefEditor key={runId} sections={brief} />

            <div className="split">
              <Checklist items={checklist} />
              <Questions questions={result.questions} />
            </div>

            <ReplyPanel key={runId} brief={brief} onApply={applyUpdates} />
          </>
        )}
      </main>

      <footer className="footer">
        Privacy: your request is not stored or logged. It is sent to an AI service only to
        generate the analysis.
      </footer>
    </>
  );
}