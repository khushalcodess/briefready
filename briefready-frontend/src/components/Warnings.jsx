export default function Warnings({ warnings, mode }) {
  const list = warnings || [];
  if (!list.length && mode !== "rules_only") return null;

  return (
    <div className="notice">
      {mode === "rules_only" && (
        <p>
          <strong>Rules-only mode:</strong> AI use nahi hua, isliye result basic hai.
        </p>
      )}
      {list.map((w, i) => (
        <p key={i}>⚠ {w}</p>
      ))}
    </div>
  );
}