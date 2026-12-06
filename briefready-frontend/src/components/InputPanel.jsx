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
      /* example na mile to chup-chaap ignore */
    } finally {
      setExLoading(false);
    }
  }

  const tooShort = text.trim().length < 10;

  return (
    <section className="card">
      <h2>1. Client ka request paste karo</h2>
      <textarea
        rows={6}
        maxLength={4000}
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder='Jaise: "Build a modern website quickly"'
      />
      <div className="row">
        <button onClick={onAnalyse} disabled={loading || tooShort}>
          {loading ? "Analyse ho raha hai..." : "Analyse"}
        </button>
        <button className="secondary" onClick={tryExample} disabled={loading || exLoading}>
          Try an example
        </button>
        <button className="secondary" onClick={() => setText("")} disabled={loading || !text}>
          Clear
        </button>
        <span className="muted">{text.length}/4000</span>
      </div>
      {loading && (
        <p className="notice">
          Server wake up ho raha hai, pehli baar 30-60 sec lag sakte hain...
        </p>
      )}
    </section>
  );
}