// Text ko slices mein todta hai, taaki quotes pe <mark> lag sake.
export function buildSegments(text, ranges) {
  const valid = ranges
    .filter(
      (r) =>
        Number.isInteger(r.start) &&
        Number.isInteger(r.end) &&
        r.start >= 0 &&
        r.end > r.start &&
        r.end <= text.length
    )
    .sort((a, b) => a.start - b.start);

  const segments = [];
  let pos = 0;
  for (const r of valid) {
    if (r.start < pos) continue; // overlap ho to skip
    if (r.start > pos) segments.push({ text: text.slice(pos, r.start) });
    segments.push({
      text: text.slice(r.start, r.end),
      kind: r.kind,
      title: r.title,
      id: r.id,
    });
    pos = r.end;
  }
  if (pos < text.length) segments.push({ text: text.slice(pos) });
  return segments;
}

export function hasSpan(it) {
  return Number.isInteger(it.start) && Number.isInteger(it.end) && it.end > it.start;
}