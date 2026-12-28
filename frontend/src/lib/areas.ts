/**
 * Where the company works.
 *
 * SOURCE: the owner, 28 December 2026: "all towns and cities in Limpopo province, and in
 * Gauteng it's only Pretoria". This replaces the list from the old ramsatelec.com site,
 * which named Sandton, Midrand, Centurion, Soweto and other places the company does not
 * serve. Do not add a Gauteng town back without the owner saying so.
 *
 * The towns are the province's main towns, grouped by its five district municipalities.
 * They are examples of "every town in Limpopo", not its limit, and the page says that.
 */
export interface Area {
  /** Part of the picture (tools/site-renders/objects/route.py). */
  id: string;
  title: string;
  towns: readonly string[];
}

export const AREAS_SERVED: readonly Area[] = [
  {
    id: "capricorn",
    title: "Polokwane and Capricorn, our base",
    towns: ["Polokwane", "Mankweng", "Seshego", "Lebowakgomo", "Mogwadi", "Morebeng", "Senwabarwana", "Alldays"],
  },
  {
    id: "vhembe",
    title: "Vhembe, in the north",
    towns: ["Thohoyandou", "Louis Trichardt (Makhado)", "Musina", "Malamulele", "Sibasa", "Elim", "Vuwani"],
  },
  {
    id: "mopani",
    title: "Mopani, in the east",
    towns: ["Tzaneen", "Giyani", "Phalaborwa", "Hoedspruit", "Modjadjiskloof", "Nkowankowa", "Letsitele", "Haenertsburg", "Gravelotte"],
  },
  {
    id: "waterberg",
    title: "Waterberg, in the west",
    towns: ["Mokopane", "Modimolle", "Bela-Bela", "Lephalale", "Thabazimbi", "Mookgophong", "Vaalwater", "Northam", "Pienaarsrivier"],
  },
  {
    id: "sekhukhune",
    title: "Sekhukhune, in the south",
    towns: ["Groblersdal", "Burgersfort", "Marble Hall", "Jane Furse", "Steelpoort", "Ohrigstad", "Roossenekal"],
  },
];

/** "a, b and c" */
export function inWords(list: readonly string[]): string {
  return list.length < 2 ? list.join("") : `${list.slice(0, -1).join(", ")} and ${list[list.length - 1]}`;
}
