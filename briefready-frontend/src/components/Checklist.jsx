import CopyButton from "./CopyButton";

export default function Checklist({ items }) {
  if (!items?.length) return null;

  const text = items
    .map((c) => `- [ ] ${c.text}${c.status ? ` (${c.status})` : ""}`)
    .join("\n");

  return (
    <section className="card">
      <div className="head">
        <h2>4. Deliverables checklist</h2>
        <CopyButton text={text} label="Copy checklist" />
      </div>
      <ul className="items">
        {items.map((c, i) => (
          <li key={i}>
            <span>
              ☐ {c.text} {c.status && <small className="muted">({c.status})</small>}
            </span>
            {c.quote && <blockquote>"{c.quote}"</blockquote>}
          </li>
        ))}
      </ul>
    </section>
  );
}