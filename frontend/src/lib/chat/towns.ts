import chat from "@/content/chat.json";
import { closest } from "@/lib/closest";
import { BASE, PHONE_DISPLAY } from "@/lib/company";
import { key, TABLE, type Place } from "@/lib/places";

import { isKnown } from "@/lib/chat/words";

/** Towns inside a sentence. The same steps as services/chatbot/places.py. */

const LONGEST = Math.max(...[...TABLE.keys()].map((k) => k.split(" ").length));
const ONE_WORD = [...TABLE.keys()].filter((k) => !k.includes(" ") && k.length >= 6);
const PROVINCES = new Set(["Limpopo", "Gauteng"]);
const BASE_TOWN = BASE.split(",")[0];
const { everywhere, pretoriaOnly } = chat.fixed;

export const inWords = (names: readonly string[]) =>
  names.length < 2 ? names.join("") : `${names.slice(0, -1).join(", ")} and ${names.at(-1)}`;

/** The places a message names, and the message without them. */
export function townsIn(text: string): { found: Place[]; rest: string } {
  const words = text.replaceAll("-", " ").match(/[\w']+/g) ?? [];
  const keys = words.map(key);
  const found: Place[] = [];
  const rest: string[] = [];
  for (let i = 0; i < words.length; ) {
    let length = Math.min(LONGEST, words.length - i);
    let place: Place | undefined;
    for (; length > 0; length--) {
      place = TABLE.get(keys.slice(i, i + length).join(" "));
      if (place) break;
    }
    if (!place) {
      length = 1;
      // One slip is allowed in a long name ("tzanen"), unless it is a word we know.
      const word = keys.at(i) ?? "";
      const near = isKnown(word) ? null : closest(word, ONE_WORD, 6);
      place = near ? TABLE.get(near) : undefined;
    }
    if (!place) rest.push(...words.slice(i, i + 1));
    else if (!found.some((p) => p.name === place?.name && p.verdict === place.verdict)) found.push(place);
    i += length;
  }
  return { found, rest: rest.join(" ") };
}

/** The whole answer about these places, from the site's own area rule. */
export function aboutTowns(named: Place[], sayYes: boolean): string {
  // "Giyani in Limpopo" is one place, not two.
  const towns = named.filter((p) => !PROVINCES.has(p.name));
  const found = towns.length > 0 ? towns : named;
  const out: string[] = [];

  const good = found.filter((p) => p.verdict === "yes").map((p) => p.name);
  const limpopo = good.filter((name) => name !== "Pretoria");
  if (good.length === 1 && good[0] === "Limpopo") {
    out.push(`${sayYes ? "Yes. " : ""}${everywhere}`);
  } else if (good.length > 0) {
    const near = good.every((name) => name === BASE_TOWN || name === "Limpopo" || name === "Pretoria");
    out.push(`${sayYes ? "Yes, we" : "We"} ${near ? "work in" : "come to"} ${inWords(good)}.`);
    if (limpopo.length === 1 && limpopo[0] === BASE_TOWN) out.push(`${BASE_TOWN} is our base.`);
    if (limpopo.length > 0) out.push(everywhere);
  }

  const check = found.filter((p) => p.verdict === "check").map((p) => p.name);
  if (check.length > 0) {
    out.push(`${pretoriaOnly} Please phone us on ${PHONE_DISPLAY} to check that we come to ${inWords(check)}.`);
  }

  const outside = found.filter((p) => p.verdict === "no" || p.verdict === "no-gauteng");
  if (outside.length > 0) {
    const rule = outside.some((p) => p.verdict === "no-gauteng") ? pretoriaOnly : everywhere;
    if (!out.join(" ").includes(rule)) out.push(rule);
    const names = outside.map((p) => p.name).filter((name) => name !== "Gauteng");
    out.push(
      names.length > 0
        ? `${inWords(names)} ${names.length === 1 ? "is" : "are"} outside that area. If you want to ask about a job there, phone us on ${PHONE_DISPLAY}.`
        : `If you are not sure about your address, phone us on ${PHONE_DISPLAY}.`,
    );
  }
  return out.join(" ");
}
