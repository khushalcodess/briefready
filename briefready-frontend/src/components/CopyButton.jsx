import { useState } from "react";

export default function CopyButton({ text, label = "Copy" }) {
  const [state, setState] = useState("idle");

  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setState("done");
    } catch {
      setState("fail");
    }
    setTimeout(() => setState("idle"), 1500);
  }

  return (
    <button className="secondary small" onClick={copy}>
      {state === "done" ? "Copied!" : state === "fail" ? "Copy fail" : label}
    </button>
  );
}