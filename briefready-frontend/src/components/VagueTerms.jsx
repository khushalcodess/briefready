export default function VagueTerms({ terms }) {
  if (!terms?.length) return null;

  // Same word bar-bar aaye to ek hi baar dikhao
  const seen = new Set();
  const unique = terms.filter((t) => {
    const k = String(t.term).toLowerCase();
    if (seen.has(k)) return false;
    seen.add(k);
    return true;
  });

  return (
    <section className="card">
      <h2>Vague words jo clear karne hain</h2>
      <ul className="items">
        {unique.map((t, i) => (
          <li key={i}>
            <span>
              <mark className="hl vague">{t.term}</mark>{" "}
              <small className="muted">({t.category})</small>
            </span>
            {t.why && <small>{t.why}</small>}
            {t.question && <small className="muted">Poochho: {t.question}</small>}
          </li>
        ))}
      </ul>
    </section>
  );
}