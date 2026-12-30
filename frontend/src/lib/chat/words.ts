import chat from "@/content/chat.json";
import { closest, stem } from "@/lib/closest";

/**
 * How visitors say things, turned into how the site says them. Rules, not AI. The same
 * steps as services/chatbot/vocabulary.py and knowledge.py, whose lists are in chat.json.
 */

/** The patterns are our own, from a file in this repository. Never build one from what a visitor typed. */
export const pattern = (source: string, flags = "i") =>
  // eslint-disable-next-line security/detect-non-literal-regexp -- see the line above
  new RegExp(source, flags);

export const wordSet = (list: string) => new Set(list.split(" ").filter(Boolean));

const { words } = chat;
const COMMON = new Set([...wordSet(words.stop), ...wordSet(words.neutral)]);
const STOP = wordSet(words.stop);
const KNOWN = new Set([...COMMON, ...wordSet(words.known)]);
const TARGETS = [...wordSet(words.targets)];
const PHRASES = words.phrases.map(([from, to]) => ({ from: pattern(from, "g"), to }));
/** Words that phrases turn into, such as "coldroom". Not slips. */
const JOINED = new Set(PHRASES.flatMap(({ to }) => to.split(" ")));
const SYNONYMS = new Map(Object.entries(words.synonyms).map(([word, also]) => [word, also.split(" ")]));
const AFRIKAANS = new Map(Object.entries(words.afrikaans));
const AFRIKAANS_WORD = pattern(`\\b(${[...AFRIKAANS.keys()].join("|")})\\b`, "g");

/** The words this service knows, for telling a slip in a town's name from an ordinary word. */
export const isKnown = (word: string) => KNOWN.has(word);

/** "goeie môre" -> "goeie more", an emoji -> a space: the characters every rule is written in. */
export function plainLetters(text: string): string {
  return text
    .replace(/[\u2018\u2019\u02bc\u00b4`]/g, "'")
    .replace(/[\u2010-\u2014\u2212]/g, "-")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f\u200b-\u200d\u2060\ufeff\u00ad]/g, "")
    .replace(/[^\t\n -~]/gu, " ");
}

function lower(text: string): string {
  let out = text.toLowerCase().replace(/[‘’]/g, "'");
  if (/\bjulle\b|\bis u\b/.test(out)) {
    // Only in a sentence that is plainly Afrikaans: "toe" is also English.
    out = out.replace(AFRIKAANS_WORD, (word) => AFRIKAANS.get(word) ?? word);
  }
  // "three-phase", "load-shedding", "call-out" -> two words, then a phrase.
  return out.replace(/(\w)[-–](?=\w)/g, "$1 ");
}

const withPhrases = (text: string) => PHRASES.reduce((out, { from, to }) => out.replace(from, to), text);
export const oneSpace = (text: string) => text.split(/\s+/).filter(Boolean).join(" ");

const mend = (text: string, leave: (word: string) => boolean) =>
  text.replace(/[a-z]{5,}/g, (word) =>
    leave(word) || KNOWN.has(word) || KNOWN.has(stem(word)) ? word : (closest(word, TARGETS) ?? word),
  );

/** `text` in lower case with single slips corrected. Unknown words stay. */
export const fixTypos = (text: string) => mend(lower(text), () => false);

/** The question in the site's vocabulary: "walk-in" -> coldroom, "db board" -> distributionboard. */
export function normalise(text: string): string {
  // Phrases first, so a joined word ("coldrooms") is not "corrected" away.
  return oneSpace(withPhrases(mend(withPhrases(lower(text)), (word) => JOINED.has(word))));
}

/** Stems that say what is wanted: no "the", no "my shop", no "please". */
export function contentOf(normalised: string): Set<string> {
  const found = normalised.match(/[a-z0-9]+/g) ?? [];
  return new Set(
    found.filter((word) => word.length > 1 && !COMMON.has(word) && !COMMON.has(stem(word))).map(stem),
  );
}

/** Stems with the site's words for the same things. */
export const expand = (stems: Iterable<string>) => new Set([...stems].flatMap((s) => [s, ...(SYNONYMS.get(s) ?? [])]));

/** The stems in a sentence that is already in good English: the site's own, or a normalised question. */
export const tokens = (text: string) =>
  expand((withPhrases(lower(text)).match(/[a-z0-9]+/g) ?? []).filter((word) => !STOP.has(word)).map(stem));
