import { hasSpan } from "../utils/highlight";

const LABELS = ["Confirmed", "Unclear", "Missing"];

function notFound(it) {
  if (it.label === "Missing") return false;
  return Boolean(it.downgraded) || Boolean(it.quote && !hasSpan(it));
}

export default function ReviewItems({ items, filter, setFilter, activeId, setActiveId }) {
  const count = (l) => items.filter((i) => i.label === l).length;
  const visible = filter === "All" ? LABELS : [filter];

  const withQuote = items.filter((i) => i.label !== "Missing" && (i.quote || i.downgraded));
  const verified = withQuote.filter((i) => i.quote && hasSpan(i) && !i.downgraded).length;
  const flagged = withQuote.length - verified;

  return (
    <section className="card" id="review">
      <div className="card-title">
        <span className="num">3</span>
        <div>
          <h2>Review</h2>
          <p className="sub">Every point is labelled. Confirmed points always carry a verified quote.</p>
        </div>
      </div>

      {withQuote.length > 0 && (
        <p className={`verify-line ${flagged ? "bad" : "ok"}`}>
          {verified} of {withQuote.length} quotes were found word for word in the request.
          {flagged > 0 && ` ${flagged} could not be verified and ${flagged === 1 ? "is" : "are"} flagged below.`}
        </p>
      )}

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
                <li
                  key={it.id}
                  className={`review-item ${cls} ${activeId === it.id ? "selected" : ""}`}
                >
                  <strong>{it.statement}</strong>
                  {it.quote && <blockquote>{it.quote}</blockquote>}
                  {it.reason && <small>{it.reason}</small>}

                  {notFound(it) && (
                    <span className="nf">
                      Not found in request
                      {it.downgraded ? ": moved from Confirmed to Unclear" : ""}
                    </span>
                  )}

                  {it.quote && hasSpan(it) && (
                    <button
                      className="secondary small show-btn"
                      onClick={() => setActiveId(it.id)}
                    >
                      Show in request
                    </button>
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