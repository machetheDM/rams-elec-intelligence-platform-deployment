import names from "@/content/places.json";
import { AREAS_SERVED } from "@/lib/areas";
import { distance } from "@/lib/closest";
import { BASE } from "@/lib/company";

/**
 * "Do you come to my town?", answered by a rule and a list. The chat answers from the
 * same two (lib/chat/towns.ts), so the site cannot say one thing and the chat another.
 *
 * The rule is the owner's (lib/areas.ts): every town in Limpopo and, in Gauteng, Pretoria
 * only. content/places.json is plain geography, which province a place is in. It is not a
 * list of places anybody has been to.
 *
 * It is a few kilobytes, so the finder fetches it when somebody starts to type.
 */
export type Verdict = "yes" | "check" | "no-gauteng" | "no";
export interface Place {
  name: string;
  verdict: Verdict;
}

/** How a name is looked up: "Bela-Bela" -> "bela bela". */
export const key = (name: string) =>
  name
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f'’]/g, "")
    .replace(/[^a-z0-9]+/g, " ")
    .trim();

/** "Louis Trichardt (Makhado)" is one town with two names. */
const siteTowns = AREAS_SERVED.flatMap((area) => area.towns.flatMap((town) => town.split(/[()]/)))
  .map((town) => town.trim())
  .filter(Boolean);

export const TABLE = new Map<string, Place>();
function add(list: readonly string[], verdict: Verdict) {
  for (const name of list) TABLE.set(key(name), { name, verdict });
}
add(names.elsewhere, "no");
add(names.gauteng, "no-gauteng");
add(names.pretoria, "check");
add(names.limpopo, "yes");
// Last, because what the site says always wins.
add(siteTowns, "yes");
add(["Pretoria", "Limpopo"], "yes");
add(["Gauteng"], "no-gauteng");
TABLE.set("pta", { name: "Pretoria", verdict: "yes" });

// Suggested in this order: the towns the site names, the rest of Limpopo, everywhere else.
const main = new Set([...siteTowns, "Pretoria"].map(key));
const rank = (k: string, place: Place) => (main.has(k) ? 0 : place.verdict === "yes" ? 1 : 2);
const LIST = [...TABLE].sort(([a, p], [b, q]) => rank(a, p) - rank(b, q) || a.localeCompare(b));

/** Places whose name, or a later word of it, starts with what has been typed. */
export function suggest(text: string, limit = 6): Place[] {
  const typed = key(text);
  if (typed.length < 2) return [];
  const starts = LIST.filter(([k]) => k.startsWith(typed));
  const later = LIST.filter(([k]) => k.includes(` ${typed}`));
  const seen = new Set<string>();
  return [...starts, ...later]
    .map(([, place]) => place)
    .filter((place) => !seen.has(place.name) && seen.add(place.name))
    .slice(0, limit);
}

/** The place meant by `text`, allowing one slip in a long name, or null. */
export function find(text: string): Place | null {
  const typed = key(text)
    .replace(/^(in|near|at) /, "")
    .replace(/ (limpopo|gauteng|south africa)$/, "");
  const exact = TABLE.get(typed) ?? TABLE.get(typed.replaceAll(" ", ""));
  if (exact || typed.length < 6) return exact ?? null;
  const near = LIST.filter(
    ([k]) => k.at(0) === typed.at(0) && k.length >= 6 && distance(typed, k) <= (typed.length >= 10 ? 2 : 1),
  );
  // Two different answers a slip away are a guess, not an answer.
  return new Set(near.map(([, p]) => p.verdict)).size === 1 ? near[0][1] : null;
}

/** The answer in words. The same rule the chatbot gives. */
export function reply(place: Place | null): string {
  if (!place) {
    return "We do not know that name. We come to every town in Limpopo, and to Pretoria, so if it is there the answer is yes. Phone us to check.";
  }
  const { name, verdict } = place;
  if (verdict === "check") return `We work in Pretoria. Please phone us to check that we come to ${name}.`;
  if (verdict === "no-gauteng") {
    return name === "Gauteng"
      ? "In Gauteng we work in Pretoria only."
      : `Sorry, ${name} is outside our area. In Gauteng we work in Pretoria only.`;
  }
  if (verdict === "no") return `Sorry, ${name} is outside our area. We work in Limpopo and in Pretoria.`;
  if (BASE.startsWith(`${name},`)) return `Yes. ${name} is our base.`;
  if (name === "Limpopo") return "Yes. We come to every town and city in Limpopo.";
  return `Yes, we come to ${name}.`;
}
