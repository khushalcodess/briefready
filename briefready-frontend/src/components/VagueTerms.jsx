export default function VagueTerms({ terms }) {
  if (!terms?.length) return null;

  const seen = new Set();
  const unique = terms.filter((t) => {
    const k = String(t.term).toLowerCase();
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });

  return (
    <section className="card">
      <div className="card-title">
        <span className="num alt">!</span>
        <div>
          <h2>Vague words to clarify</h2>
          <p className="sub">These words mean different things to different people.</p>
        </div>
      </div>
      <ul className="items">
        {unique.map((t, i) => (
          <li key={i}>
            <span>
              <mark className="hl vague">{t.term}</mark>{" "}
              <small>{t.category}</small>
            </span>
            {t.why && <span className="why">{t.why}</span>}
            {t.question && <small>Ask: {t.question}</small>}
          </li>
        ))}
      </ul>
    </section>
  );
}