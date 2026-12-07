import CopyButton from "./CopyButton";

export default function Checklist({ items }) {
  if (!items?.length) return null;

  const text = items
    .map((c) => `- [ ] ${c.text}${c.status ? ` (${c.status})` : ""}`)
    .join("\n");

  return (
    <section className="card">
      <div className="head">
        <div className="card-title">
          <span className="num">5</span>
          <div>
            <h2>Deliverables checklist</h2>
            <p className="sub">What the work should include.</p>
          </div>
        </div>
        <CopyButton text={text} label="Copy checklist" />
      </div>
      <ul className="items">
        {items.map((c, i) => (
          <li key={i}>
            <span className="check">
              <span className="box" />
              <span>
                {c.text} {c.status && <small>({c.status})</small>}
              </span>
            </span>
            {c.quote && <blockquote>{c.quote}</blockquote>}
          </li>
        ))}
      </ul>
    </section>
  );
}