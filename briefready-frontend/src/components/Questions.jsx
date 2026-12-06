import CopyButton from "./CopyButton";

export default function Questions({ questions }) {
  if (!questions?.length) return null;

  const all = questions.map((q, i) => `${i + 1}. ${q.question}`).join("\n");

  return (
    <section className="card">
      <div className="head">
        <h2>5. Client se poochne wale sawaal</h2>
        <CopyButton text={all} label="Copy all questions" />
      </div>
      <ul className="items">
        {questions.map((q, i) => (
          <li key={i}>
            <div className="qrow">
              <span>
                <span className={`prio ${String(q.priority).toLowerCase()}`}>{q.priority}</span>{" "}
                {q.question}
              </span>
              <CopyButton text={q.question} />
            </div>
            {q.quote && <blockquote>"{q.quote}"</blockquote>}
          </li>
        ))}
      </ul>
    </section>
  );
}