export default function Warnings({ warnings, mode }) {
  const list = warnings || [];
  if (!list.length && mode !== "rules_only") return null;

  return (
    <div className="notice">
      {mode === "rules_only" && (
        <p>
          <strong>Basic mode:</strong> the AI service was not used, so the result is based on rules only.
        </p>
      )}
      {list.map((w, i) => (
        <p key={i}>{w}</p>
      ))}
    </div>
  );
}