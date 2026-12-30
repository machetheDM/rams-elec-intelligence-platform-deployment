import { AREAS_SERVED } from "@/lib/areas";
import { QUESTIONS } from "@/lib/questions";
import { SERVICE_GROUPS } from "@/lib/services";
import { PAGES, withTown } from "@/lib/site";

/**
 * The site search. It runs in the visitor's browser over the site's own words, so nothing
 * they type is sent anywhere, and it works on a static site with no server.
 */
export interface Hit {
  kind: "Service" | "Question" | "Town" | "Page";
  title: string;
  href: string;
  about: string;
}

/** Words customers use that the site's own text does not. Searched, never shown. */
const ALSO = new Map([
  ["refrigeration", "fridge fridges freezer freezers coldroom walkin walk-in chiller cooler gas regas leaking ice"],
  ["electrical", "electrician db fuse fusebox plug plugs socket sockets light lights earth leakage coc certificate"],
  ["hvac", "aircon ac air con cooling heating heater split unit"],
  ["backup-power", "generator genset inverter loadshedding load-shedding eskom outage blackout"],
  ["kitchen-equipment", "stove restaurant bakery catering oven ice maker"],
  ["emergency", "urgent help now emergency no power out sparks smoke burning broken weekend"],
]);

const words = (text: string) =>
  text
    .toLowerCase()
    .replace(/['’]/g, "")
    .split(/[^a-z0-9@]+/)
    .filter(Boolean);

interface Entry extends Hit {
  inTitle: string[];
  inAlso: string[];
  inText: string[];
}
const entry = (hit: Hit, also = "", text = hit.about): Entry => ({
  ...hit,
  inTitle: words(hit.title),
  inAlso: words(also),
  inText: words(text),
});

const ENTRIES: readonly Entry[] = [
  ...SERVICE_GROUPS.map((s) =>
    entry(
      { kind: "Service", title: s.title, href: `/services/${s.id}`, about: s.summary },
      ALSO.get(s.id),
      [s.summary, ...s.includes].join(" "),
    ),
  ),
  ...QUESTIONS.map((q) =>
    entry({ kind: "Question", title: q.question, href: `/questions#${q.id}`, about: q.answer }),
  ),
  ...AREAS_SERVED.flatMap((area) =>
    area.towns.map((town) =>
      entry({
        kind: "Town",
        title: town,
        href: withTown("/areas", town.split(" (")[0]),
        about: "Our teams come here.",
      }),
    ),
  ),
  entry({ kind: "Town", title: "Pretoria", href: withTown("/areas", "Pretoria"), about: "Our teams come here." }),
  ...PAGES.map((p) => entry({ kind: "Page", title: p.title, href: p.href, about: p.about }, p.also)),
];

const SMALL_WORDS = new Set(
  "a an and any are at be can could do does for from have how i if in is it me my need not of on or our please so that the there this to us want we what when where which who will with you your".split(
    " ",
  ),
);

/** "fridges" finds "fridge", and "refrig" finds "refrigeration". */
const meets = (typed: string, word: string) =>
  word.startsWith(typed) || (word.length >= 4 && typed.startsWith(word));

export function search(text: string, limit = 7): Hit[] {
  const all = words(text);
  const useful = all.filter((w) => !SMALL_WORDS.has(w));
  const asked = useful.length ? useful : all;
  if (!asked.length || text.trim().length < 2) return [];

  return ENTRIES.flatMap((e) => {
    let found = 0;
    let score = 0;
    for (const w of asked) {
      const here =
        (e.inTitle.some((x) => meets(w, x)) ? 6 : 0) +
        (e.inAlso.some((x) => meets(w, x)) ? 4 : 0) +
        (e.inText.some((x) => meets(w, x)) ? 1 : 0);
      if (here) found += 1;
      score += here;
    }
    if (!found) return [];
    // How many of the words it knows comes first; a service beats a page that says the same.
    return [{ e, rank: found * 100 + score + (e.kind === "Service" ? 3 : e.kind === "Question" ? 1 : 0) }];
  })
    .sort((a, b) => b.rank - a.rank)
    .slice(0, limit)
    .map(({ e }) => ({ kind: e.kind, title: e.title, href: e.href, about: e.about }));
}
