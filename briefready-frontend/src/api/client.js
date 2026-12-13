const API_URL = import.meta.env.VITE_API_URL;

async function request(path, options) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 90000);
  let res;
  try {
    res = await fetch(`${API_URL}${path}`, { ...options, signal: controller.signal });
  } catch (e) {
    throw new Error(
      e.name === "AbortError"
        ? "Server ne bahut der laga di. Ek baar aur try karo."
        : "Server tak pahunch nahi paye. Thodi der baad dobara try karo."
    );
  } finally {
    clearTimeout(timer);
  }
  if (!res.ok) {
        if (res.status === 404) {
      throw new Error("This feature is not available right now. Please refresh and try again.");
    }
    let detail = "";
    try {
      const data = await res.json();
      if (typeof data.detail === "string") detail = data.detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail || `Server error (${res.status})`);
  }
  return res.json();
}
export const analyze = (text) =>
  request("/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });

export const getExamples = () => request("/examples");

export const sendReply = (payload) =>
  request("/reply", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });