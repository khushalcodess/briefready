import CopyButton from "./CopyButton";

const ORDER = { high: 0, medium: 1, low: 2 };
const rank = (q) => ORDER[String(q.priority).toLowerCase()] ?? 3;

export default function Questions({ questions }) {
  if (!questions?.length) return null;

  const sorted = [...questions].sort((a, b) => rank(a) - rank(b));
  const list = sorted.map((q, i) => `${i + 1}. ${q.question}`).join("\n");

  const email =
    `Subject: A few questions about your project\n\n` +
    `Hi,\n\nThanks for your request. Before I start, could you help me with a few points so I get it right?\n\n` +
    `${list}\n\nOnce I have your answers, I can confirm the scope and timeline.\n\nThanks,\n[Your name]`;

  const whatsapp =
    `Hi! Thanks for your message. A few quick questions before I start:\n\n` +
    sorted.map((q, i) => `${i + 1}) ${q.question}`).join("\n") +
    `\n\nThanks!`;

  return (
    <section className="card">
      <div className="head">
        <div className="card-title">
          <span className="num">6</span>
          <div>
            <h2>Questions for the client</h2>
            <p className="sub">Ordered by impact: the ones that block the work come first.</p>
          </div>
        </div>
      </div>
      <div className="row copy-row">
        <CopyButton text={email} label="Copy as email" />
        <CopyButton text={whatsapp} label="Copy as WhatsApp" />
        <CopyButton text={list} label="Copy plain list" />
      </div>
      <ul className="items">
        {sorted.map((q, i) => (
          <li key={i}>
            <div className="qrow">
              <span>
                <span className={`prio ${String(q.priority).toLowerCase()}`}>{q.priority}</span>{" "}
                {q.question}
              </span>
              <CopyButton text={q.question} />
            </div>
            {q.quote && <blockquote>{q.quote}</blockquote>}
          </li>
        ))}
      </ul>
    </section>
  );
}