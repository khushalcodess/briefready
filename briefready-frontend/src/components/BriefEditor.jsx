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
        <div className="card-title">
          <span className="num">4</span>
          <div>
            <h2>Draft brief</h2>
            <p className="sub">
              Only verified, confirmed details are filled in. Everything else stays "To be confirmed". You can edit any section.
            </p>
          </div>
        </div>
        <CopyButton text={fullText} label="Copy brief" />
      </div>
      <div className="brief-grid">
        {sections.map((s) => {
          const tbc = s.status === "to_be_confirmed";
          return (
            <div key={s.key} className={`section ${tbc ? "tbc" : "ok"}`}>
              <label>
                <strong>{s.title}</strong>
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
                <small>Source: {s.quotes.map((q) => `"${q}"`).join(", ")}</small>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}