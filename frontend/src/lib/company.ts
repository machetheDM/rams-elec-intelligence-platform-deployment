/**
 * The company's own details — one source of truth.
 *
 * WHY THIS FILE EXISTS
 * --------------------
 * These were duplicated across ContactSection, Footer, EnquiryForm and the 404
 * page. A fabricated phone number ("+27 83 453 0607") reached three of those
 * before anyone noticed, because nothing tied them together and nothing said
 * where the real value came from. Every value here now carries its source.
 *
 * SOURCE. Phone: the live ramsatelec.com site. Email, address and hours: the owner,
 * 28 December 2026, replacing what that older site still shows.
 *
 * The brief for the public site is explicit that the contact details must match
 * what the company's invoices print. If any value below disagrees with an
 * invoice, the invoice wins — change it here and nowhere else.
 */

/** Primary phone number. */
export const PHONE_DISPLAY = "+27 71 101 8493";

/** Same number, dial-safe. Derived rather than retyped. */
export const PHONE_HREF = `tel:${PHONE_DISPLAY.replace(/[^+\d]/g, "")}`;

/**
 * The company's address on its own domain. It reaches the company inbox today, and it is
 * the address its invoices print.
 *
 * NOT info@: nothing receives mail there until the owner adds it, so publishing it would
 * send enquiries into a void. When it is live, change this one line.
 */
export const EMAIL = "invoices@ramsatelec.co.za";
export const EMAIL_HREF = `mailto:${EMAIL}`;

/**
 * Where the company works. Every town in Limpopo and, in Gauteng, Pretoria only: the
 * owner, 28 December 2026. The towns themselves are in lib/areas.ts.
 */
export const AREAS = "Limpopo and Pretoria";

/** Base of operations, short form. */
export const BASE = "Polokwane, Limpopo";

/** Address lines. 0727 is the postal code. */
export const ADDRESS_LINES = [
  "A287 B Mogaladi Park, Mankweng",
  "Polokwane, 0727",
  "Limpopo, South Africa",
];

/** Opening hours. Emergencies are taken by phone on any day; see services.ts. */
export const HOURS_LINES: ReadonlyArray<{ days: string; time: string }> = [
  { days: "Mon – Fri", time: "07:00 – 18:00" },
  { days: "Saturday", time: "08:00 – 16:00" },
  { days: "Sunday", time: "08:00 – 14:00" },
];

/** One-line summary for tight spaces such as the hero. */
export const HOURS = "Mon – Fri 07:00–18:00 · Sat 08:00–16:00 · Sun 08:00–14:00";

/** The year the company says it started, from the live site's own copy. */
export const SINCE = 2011;

/**
 * What the company does, in plain words, for the hero and meta description.
 * Deliberately concrete: the services a customer would search for, not a
 * positioning statement.
 */
export const WHAT_WE_DO =
  "Cold rooms, refrigeration, electrical installations and certificates of compliance, air conditioning, commercial kitchen equipment repairs, and emergency call-outs.";
