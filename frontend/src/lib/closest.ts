/**
 * Spelling slips. The website's half of services/chatbot/vocabulary.py; the town finder
 * uses it as well.
 */

/** Letters to add, drop or change to get from one word to the other. Two neighbours the wrong way round count once. */
export function distance(a: string, b: string): number {
  let before: number[] = [];
  let row = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    const next = [i];
    for (let j = 1; j <= b.length; j++) {
      const same = a.charAt(i - 1) === b.charAt(j - 1);
      let cost = Math.min(at(row, j) + 1, at(next, j - 1) + 1, at(row, j - 1) + (same ? 0 : 1));
      const swapped = i > 1 && j > 1 && a.charAt(i - 1) === b.charAt(j - 2) && a.charAt(i - 2) === b.charAt(j - 1);
      if (swapped) cost = Math.min(cost, at(before, j - 2) + 1);
      next.push(cost);
    }
    before = row;
    row = next;
  }
  return at(row, b.length);
}

const at = (row: readonly number[], i: number) => row.at(i) ?? 0;

/** Crude on purpose: enough that "rooms" meets "room" and "installation" meets "installing". */
export function stem(word: string): string {
  if (word.endsWith("ies") && word.length > 5) return `${word.slice(0, -3)}y`;
  let out = word;
  const suffix = ["ations", "ation", "ing", "ed", "es", "s"].find(
    (end) => word.length > end.length + 2 && word.endsWith(end),
  );
  if (suffix && !(suffix === "s" && word.endsWith("ss"))) {
    out = word.slice(0, -suffix.length);
    const last = out.slice(-1);
    // tripping -> tripp -> trip
    if (out.length > 3 && last === out.slice(-2, -1) && !"lsz".includes(last)) out = out.slice(0, -1);
  }
  return out.endsWith("e") && out.length > 4 ? out.slice(0, -1) : out;
}

/** The one known word a slip away from `word`, or null if there is no clear one. */
export function closest(word: string, known: Iterable<string>, shortest = 5): string | null {
  if (word.length < shortest) return null;
  const limit = word.length >= 10 ? 2 : 1;
  const near: { word: string; slips: number }[] = [];
  for (const k of known) {
    if (k.charAt(0) !== word.charAt(0) || k.length < shortest || Math.abs(k.length - word.length) > limit) continue;
    const slips = distance(word, k);
    if (slips <= limit) near.push({ word: k, slips });
  }
  near.sort((a, b) => a.slips - b.slips || (a.word < b.word ? -1 : 1));
  const [best, second] = near;
  if (!best) return null;
  // "generators" and "generator" are the same idea. Two different ideas are a guess.
  if (second && second.slips === best.slips && stem(second.word) !== stem(best.word)) return null;
  return best.word;
}
