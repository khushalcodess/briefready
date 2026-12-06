import { useState } from "react";
import { analyze } from "./api/client";
import InputPanel from "./components/InputPanel";
import OriginalText from "./components/OriginalText";
import ReviewItems from "./components/ReviewItems";
import BriefEditor from "./components/BriefEditor";
import Checklist from "./components/Checklist";
import Questions from "./components/Questions";
import Warnings from "./components/Warnings";
import VagueTerms from "./components/VagueTerms";
import "./App.css";

export default function App() {
  const [text, setText] = useState("");
  const [result, setResult] = useState(null);
  const [runId, setRunId] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function onAnalyse() {
    setLoading(true);
    setError("");
    try {
      const data = await analyze(text);
      setResult(data);
      setRunId((n) => n + 1); // naye result par brief editor reset ho
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="container">
      <h1>BriefReady</h1>
      <p className="muted">
        Vague project request paste karo, draft brief pao. Assumptions kabhi facts nahi banenge.
      </p>

      <InputPanel text={text} setText={setText} onAnalyse={onAnalyse} loading={loading} />
      {error && <p className="error">{error}</p>}

      {result && (
        <>
          <Warnings warnings={result.warnings} mode={result.mode} />
          <div className="split">
            <OriginalText
              text={result.original_text}
              items={result.items}
              vagueTerms={result.vague_terms}
            />
            <ReviewItems items={result.items} summary={result.summary} />
          </div>
          <VagueTerms terms={result.vague_terms} />
          <BriefEditor key={runId} sections={result.brief} />
          <Checklist items={result.checklist} />
          <Questions questions={result.questions} />
        </>
      )}

      <footer className="muted">
        Privacy: tumhari request store ya log nahi hoti. Analysis ke liye ek AI service ko bheji jati hai.
      </footer>
    </main>
  );
}