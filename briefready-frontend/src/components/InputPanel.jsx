import { useRef, useState } from "react";
import { getExamples } from "../api/client";

export default function InputPanel({ text, setText, onAnalyse, loading }) {
  const [exLoading, setExLoading] = useState(false);
  const cache = useRef(null);
  const idx = useRef(0);

  async function tryExample() {
    setExLoading(true);
    try {
      if (!cache.current) {
        const list = await getExamples();
        const arr = Array.isArray(list) ? list : list.examples || [];
        cache.current = arr
          .map((p) => (typeof p === "string" ? p : p.text || ""))
          .filter(Boolean);
      }
      if (cache.current.length) {
        setText(cache.current[idx.current % cache.current.length]);
        idx.current += 1;
      }
    } catch {
      /* ignore */
    } finally {
      setExLoading(false);
    }
  }

  const tooShort = text.trim().length < 10;

  return (
    <section className="card input-card">
      <div className="card-title">
        <span className="num">1</span>
        <div>
          <h2>Client request</h2>
          <p className="sub">Paste the message exactly as you received it (10 to 4000 characters).</p>
        </div>
      </div>
      <textarea
        rows={6}
        maxLength={4000}
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Example: Build a modern website quickly"
      />
      <div className="row">
        <button onClick={onAnalyse} disabled={loading || tooShort}>
          {loading ? "Analysing..." : "Analyse request"}
        </button>
        <button className="secondary" onClick={tryExample} disabled={loading || exLoading}>
          Try an example
        </button>
        <button className="secondary" onClick={() => setText("")} disabled={loading || !text}>
          Clear
        </button>
        <span className="muted counter">{text.length} / 4000</span>
      </div>
      {loading && (
        <p className="notice">
          Please wait. If the server was idle, the first request can take up to a minute.
        </p>
      )}
    </section>
  );
}