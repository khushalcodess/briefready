import { useEffect, useRef } from "react";
import { buildSegments, hasSpan } from "../utils/highlight";

export default function OriginalText({ text, items, vagueTerms, activeId }) {
  const activeRef = useRef(null);

  const active = items.find((i) => i.id === activeId && hasSpan(i));

  let ranges = [
    ...items
      .filter((i) => i.quote && hasSpan(i))
      .map((i) => ({
        id: i.id,
        start: i.start,
        end: i.end,
        kind: i.label.toLowerCase(),
        title: `${i.label}: ${i.statement}`,
      })),
    ...(vagueTerms || []).map((v) => ({
      start: v.start,
      end: v.end,
      kind: "vague",
      title: `Vague: ${v.why}`,
    })),
  ];

  // Jo item select hai uski range pehle rakho, baaki overlap wali hata do
  if (active) {
    ranges = ranges.filter(
      (r) => r.id === active.id || r.end <= active.start || r.start >= active.end
    );
  }

  const segments = buildSegments(text, ranges);

  useEffect(() => {
    if (activeId && activeRef.current) {
      activeRef.current.scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, [activeId]);

  return (
    <section className="card" id="original">
      <div className="card-title">
        <span className="num">2</span>
        <div>
          <h2>Original request</h2>
          <p className="sub">
            Click "Show in request" on any point to find its exact quote here.
          </p>
        </div>
      </div>
      <div className="legend">
        <mark className="hl confirmed">Confirmed</mark>
        <mark className="hl unclear">Unclear</mark>
        <mark className="hl vague">Vague word</mark>
      </div>
      <p className="original">
        {segments.map((s, i) =>
          s.kind ? (
            <mark
              key={i}
              ref={s.id && s.id === activeId ? activeRef : null}
              className={`hl ${s.kind} ${s.id && s.id === activeId ? "active" : ""}`}
              title={s.title}
            >
              {s.text}
            </mark>
          ) : (
            <span key={i}>{s.text}</span>
          )
        )}
      </p>
    </section>
  );
}