/**
 * What the company does — one source for the home page and /services.
 *
 * NO PRICES AND NO RESPONSE-TIME PROMISES, deliberately.
 *
 * The previous /services page published twelve price ranges ("R3,500 –
 * R15,000") and response times ("1 hour", "Same day"). Nothing in the
 * repository recorded where they came from — no rate card, no source note —
 * unlike the hero and About copy, which are recorded as taken from the live
 * ramsatelec.com site. Published prices on a commercial site are a
 * representation to consumers, so they are not repeated here. If the owner
 * supplies a real rate card, add it with its source; until then a visitor is
 * asked to request a quote, which is what actually happens.
 *
 * The service names and scope descriptions are kept: they describe the kinds of
 * work the company lists, not a quantity anyone can hold it to.
 *
 * "24/7" for emergencies is the company's own claim from its live site (see
 * AboutSection's source note and the Sunday line in company.ts HOURS_LINES).
 */

export interface ServiceGroup {
  /** Anchor on /services, e.g. /services#refrigeration. */
  id: string;
  title: string;
  /** One sentence, for the home page. */
  summary: string;
  /** What a customer can ask for. */
  includes: string[];
  /** How a typical job of this kind runs, in order. */
  howItRuns: string[];
}

export const SERVICE_GROUPS: ServiceGroup[] = [
  {
    id: "refrigeration",
    title: "Cold rooms and refrigeration",
    summary:
      "Cold rooms, chillers and condensers for shops, warehouses and anyone whose stock spoils when the temperature drifts.",
    includes: [
      "New cold room installations, sized to what you store",
      "Repairs: compressors, refrigerant recharge, thermostats, door seals",
      "Condenser and evaporator servicing",
      "Planned maintenance visits",
    ],
    howItRuns: [
      "You tell us what is wrong, or what you need to keep cold.",
      "A technician inspects on site and explains the fix or the design.",
      "You get a written quote before any work starts.",
      "The work is done, tested at temperature, and handed over.",
    ],
  },
  {
    id: "electrical",
    title: "Electrical installations and CoC",
    summary:
      "Distribution boards, wiring and certificates of compliance to SANS 10142, for homes, shops and industrial sites.",
    includes: [
      "Distribution board upgrades with earth leakage protection",
      "New wiring, including three-phase for commercial and industrial sites",
      "Compliance inspections and certificates of compliance (CoC)",
      "Surge protection",
    ],
    howItRuns: [
      "You describe the property and what the work is for.",
      "A qualified electrician inspects and tests the installation.",
      "You get a written quote, and a list of any faults found.",
      "Work is done to SANS 10142 and a CoC is issued where it applies.",
    ],
  },
  {
    id: "hvac",
    title: "Air conditioning",
    summary:
      "Split, multi-split and ducted air conditioning — installed, serviced and repaired.",
    includes: [
      "Split and multi-split unit installations",
      "Ducted systems for offices and retail",
      "Servicing: filters, coils, gas, drainage",
      "Fault finding and repairs",
    ],
    howItRuns: [
      "You tell us the space and how it is used.",
      "We check the site and recommend a unit size and position.",
      "You get a written quote.",
      "The unit is installed, commissioned and explained to you.",
    ],
  },
  {
    id: "backup-power",
    title: "Backup power",
    summary:
      "Generators, changeover switches and surge protection so load-shedding does not stop your work.",
    includes: [
      "Generator installation with manual or automatic changeover",
      "Generator servicing and load testing",
      "Surge protection for the whole building",
    ],
    howItRuns: [
      "You tell us what must keep running when the power goes.",
      "We work out the load and recommend a set-up.",
      "You get a written quote.",
      "It is installed, tested under load, and handed over.",
    ],
  },
  {
    id: "emergency",
    title: "Emergency call-outs",
    summary:
      "Power failures, tripping boards and cold room breakdowns — any day of the week, including Sundays.",
    includes: [
      "Power failures and tripping breakers",
      "Cold room and fridge breakdowns",
      "Burning smells, sparking sockets and other electrical faults",
    ],
    howItRuns: [
      "Phone us. Emergencies are handled by phone, not by the online form.",
      "We ask what has happened and tell you whether it is safe to wait.",
      "A technician comes out, makes it safe, and fixes what can be fixed.",
    ],
  },
];
