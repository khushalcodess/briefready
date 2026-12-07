const LABELS = ["Confirmed", "Unclear", "Missing"];

export default function ReviewItems({ items, filter, setFilter }) {
  const count = (l) => items.filter((i) => i.label === l).length;
  const visible = filter === "All" ? LABELS : [filter];

  return (
    <section className="card" id="review">
      <div className="card-title">
        <span className="num">3</span>
        <div>
          <h2>Review</h2>
          <p className="sub">Every point is labelled. Confirmed points always carry a verified quote.</p>
        </div>
      </div>

      <div className="filters" role="tablist">
        {["All", ...LABELS].map((f) => (
          <button
            key={f}
            role="tab"
            aria-selected={filter === f}
            className={`chip ${filter === f ? "active" : ""}`}
            onClick={() => setFilter(f)}
          >
            {f} ({f === "All" ? items.length : count(f)})
          </button>
        ))}
      </div>

      {visible.map((label) => {
        const group = items.filter((i) => i.label === label);
        if (!group.length) return null;
        const cls = label.toLowerCase();
        return (
          <div key={label} className="group">
            <h3>
              <span className={`tag ${cls}`}>{label}</span>
              <span className="count">{group.length}</span>
            </h3>
            <ul className="review-list">
              {group.map((it) => (
                <li key={it.id} className={`review-item ${cls}`}>
                  <strong>{it.statement}</strong>
                  {it.quote && <blockquote>{it.quote}</blockquote>}
                  {it.reason && <small>{it.reason}</small>}
                  {it.downgraded && (
                    <small className="warn">
                      Quote could not be verified, so this was moved to Unclear.
                    </small>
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