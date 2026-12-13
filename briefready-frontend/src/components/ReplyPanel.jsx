import { useState } from "react";
import { sendReply } from "../api/client";
import { buildSegments } from "../utils/highlight";

export default function ReplyPanel({ brief, onApply }) {
  const [text, setText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [out, setOut] = useState(null);

  const openCount = brief.filter((s) => s.status !== "confirmed").length;
  const tooShort = text.trim().length < 5;

  async function submit() {
    if (loading) return;
    setLoading(true);
    setError("");
    try {
      const data = await sendReply({
        reply_text: text,
        sections: brief.map((s) => ({ key: s.key, title: s.title, status: s.status })),
      });
      setOut({ ...data, sent: text });
      if (data.updates?.length) onApply(data.updates);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  const segments = out
    ? buildSegments(
        out.sent,
        out.updates.map((u) => ({
          id: u.key, start: u.start, end: u.end, kind: "confirmed", title: `Confirmed: ${u.title}`,
        }))
      )
    : [];

  return (
    <section className="card" id="reply">
      <div className="card-title">
        <span className="num">+</span>
        <div>
          <h2>Client reply</h2>
          <p className="sub">
            Paste the client's answer. A "To be confirmed" section becomes Confirmed only if the
            reply contains its exact words.
          </p>
        </div>
      </div>

      {openCount === 0 ? (
        <p className="verify-line ok">Every brief section is confirmed.</p>
      ) : (
        <>
          <textarea
            rows={4}
            maxLength={4000}
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Example: Hi! I need it by 20 December. Budget is Rs 15,000."
          />
          <div className="row">
            <button onClick={submit} disabled={loading || tooShort}>
              {loading ? "Checking reply..." : "Update brief from reply"}
            </button>
            <button className="secondary" onClick={() => { setText(""); setOut(null); setError(""); }} disabled={loading || (!text && !out)}>
              Clear
            </button>
            <span className="muted counter">{openCount} section(s) still open</span>
          </div>
        </>
      )}

      {error && <p className="error">{error}</p>}

      {out && (
        <div className="reply-out">
          <p className={`verify-line ${out.updates.length ? "ok" : "bad"}`}>
            {out.updates.length
              ? `${out.updates.length} section(s) confirmed from the reply. The brief above is updated.`
              : "No section could be confirmed from this reply."}
          </p>
          <h3 className="mini">Client's reply (highlighted quotes are the sources)</h3>
          <p className="original">
            {segments.map((s, i) =>
              s.kind ? <mark key={i} className="hl confirmed" title={s.title}>{s.text}</mark> : <span key={i}>{s.text}</span>
            )}
          </p>
          {out.rejected.length > 0 && (
            <>
              <h3 className="mini">Not used</h3>
              <ul className="items">
                {out.rejected.map((r, i) => (
                  <li key={i}><strong>{r.title}</strong><span className="nf">Quote not found in reply</span></li>
                ))}
              </ul>
            </>
          )}
          {out.still_open.length > 0 && (
            <>
              <h3 className="mini">Still to be confirmed</h3>
              <ul className="items">
                {out.still_open.map((s) => (
                  <li key={s.key}><strong>{s.title}</strong><small>{s.reason}</small></li>
                ))}
              </ul>
            </>
          )}
          <p className="muted">The readiness panel above reflects the original request only.</p>
        </div>
      )}
    </section>
  );
}