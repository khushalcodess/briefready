const DECISIONS = [
  { key: "deliverable", label: "Deliverable", critical: true },
  { key: "scope", label: "Pages or scope", critical: true },
  { key: "feature", label: "Key features", critical: true },
  { key: "content", label: "Content", critical: true },
  { key: "deadline", label: "Deadline", critical: true },
  { key: "done_criteria", label: "Definition of done", critical: true },
  { key: "style", label: "Style direction", critical: false },
  { key: "budget", label: "Budget", critical: false },
];

function statusFor(items, key) {
  const group = items.filter((i) => String(i.category).toLowerCase() === key);
  if (group.some((i) => i.label === "Confirmed")) return "confirmed";
  if (group.some((i) => i.label === "Unclear")) return "unclear";
  return "missing";
}

export default function ReadinessPanel({ items }) {
  const rows = DECISIONS.map((d) => ({ ...d, status: statusFor(items, d.key) }));
  const confirmed = rows.filter((r) => r.status === "confirmed").length;
  const blockers = rows.filter((r) => r.critical && r.status !== "confirmed");
  const ready = blockers.length === 0;

  return (
    <section className={`card readiness ${ready ? "ready" : "blocked"}`}>
      <div className="card-title">
        <span className="num">{ready ? "✓" : "!"}</span>
        <div>
          <h2>{ready ? "Ready to start" : "Needs decisions before starting"}</h2>
          <p className="sub">
            {confirmed} of {rows.length} key decisions are confirmed by the client's own words.
            This is a coverage check, not a quality score.
          </p>
        </div>
      </div>
      {!ready && (
        <p className="muted">Open critical decisions: {blockers.map((b) => b.label).join(", ")}.</p>
      )}
      <div className="decision-grid">
        {rows.map((r) => (
          <div key={r.key} className={`decision ${r.status}`}>
            <span>{r.label}</span>
            <span className={`tag ${r.status}`}>
              {r.status === "confirmed" ? "Confirmed" : r.status === "unclear" ? "Unclear" : "Missing"}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}