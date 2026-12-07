import { buildSegments } from "../utils/highlight";

export default function OriginalText({ text, items, vagueTerms }) {
  const ranges = [
    ...items
      .filter((i) => i.quote && i.start != null && i.end != null)
      .map((i) => ({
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

  const segments = buildSegments(text, ranges);

  return (
    <section className="card">
      <div className="card-title">
        <span className="num">2</span>
        <div>
          <h2>Original request</h2>
          <p className="sub">Highlighted words are linked to the review. Hover for details.</p>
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
            <mark key={i} className={`hl ${s.kind}`} title={s.title}>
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