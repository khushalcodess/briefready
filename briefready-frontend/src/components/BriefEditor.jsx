import { useState } from "react";
import CopyButton from "./CopyButton";

const TBC = "To be confirmed";

export default function BriefEditor({ sections }) {
  const [values, setValues] = useState(() =>
    Object.fromEntries(sections.map((s) => [s.key, s.value || TBC]))
  );

  const fullText = sections
    .map((s) => `${s.title}\n${values[s.key]?.trim() || TBC}`)
    .join("\n\n");

  return (
    <section className="card">
      <div className="head">
        <h2>3. Draft brief (edit kar sakte ho)</h2>
        <CopyButton text={fullText} label="Copy brief" />
      </div>
      <p className="muted">
        Sirf verified Confirmed details yahan aati hain. Baaki "To be confirmed" rehta hai.
      </p>
      {sections.map((s) => {
        const tbc = s.status === "to_be_confirmed";
        return (
          <div key={s.key} className={`section ${tbc ? "tbc" : "ok"}`}>
            <label>
              <strong>{s.title}</strong>{" "}
              <span className={`tag ${tbc ? "unclear" : "confirmed"}`}>
                {tbc ? "To be confirmed" : "Confirmed"}
              </span>
            </label>
            <textarea
              rows={3}
              value={values[s.key]}
              onChange={(e) => setValues({ ...values, [s.key]: e.target.value })}
            />
            {s.quotes?.length > 0 && (
              <small className="muted">
                Source: {s.quotes.map((q) => `"${q}"`).join(", ")}
              </small>
            )}
          </div>
        );
      })}
    </section>
  );
}