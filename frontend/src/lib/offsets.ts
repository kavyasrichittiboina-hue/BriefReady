/**
 * The backend reports offsets in code points; JavaScript strings are indexed in
 * UTF-16 units. Returns null unless the range reproduces the quote exactly.
 */
export function locateQuote(
  source: string,
  quote: string | null,
  startOffset: number | null,
  endOffset: number | null,
): { start: number; end: number } | null {
  if (!quote || startOffset === null || endOffset === null) return null;
  const points = Array.from(source);
  if (startOffset < 0 || endOffset <= startOffset || endOffset > points.length) return null;
  const start = points.slice(0, startOffset).join("").length;
  const end = start + points.slice(startOffset, endOffset).join("").length;
  return source.slice(start, end) === quote ? { start, end } : null;
}
