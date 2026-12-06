const LABELS = ["Confirmed", "Unclear", "Missing"];

export default function ReviewItems({ items, summary }) {
  return (
    <section className="card">
      <h2>2. Review</h2>
      {summary && (
        <p className="muted">
          Confirmed: {summary.confirmed} | Unclear: {summary.unclear} | Missing: {summary.missing}
        </p>
      )}
      {LABELS.map((label) => {
        const group = items.filter((i) => i.label === label);
        if (!group.length) return null;
        return (
          <div key={label}>
            <h3 className={`tag ${label.toLowerCase()}`}>{label} ({group.length})</h3>
            <ul className="items">
              {group.map((it) => (
                <li key={it.id}>
                  <strong>{it.statement}</strong>
                  {it.quote && <blockquote>"{it.quote}"</blockquote>}
                  {it.reason && <small>{it.reason}</small>}
                  {it.downgraded && (
                    <small className="warn">Quote verify nahi hua, isliye Unclear kiya gaya.</small>
                  )}
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </section>
  );
}