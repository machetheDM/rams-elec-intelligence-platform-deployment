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
 * SOURCE for the phone, email, address and hours: the live ramsatelec.com site,
 * as replicated in this repo's ContactSection (whose header said "Replicates the
 * contact details from the live ramsatelec.com site. No fabricated or inferred
 * information.") and Footer, both of which agreed with each other.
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
 * Current, working email address.
 *
 * NOT info@ramsatelec.co.za: that mailbox receives nothing today, so publishing
 * it would send enquiries into a void. It replaces this only once the owner
 * says it is live.
 */
export const EMAIL = "ramsatelec@gmail.com";
export const EMAIL_HREF = `mailto:${EMAIL}`;

/**
 * Where the company works. Every town in Limpopo and, in Gauteng, Pretoria only: the
 * owner, 28 December 2026. The towns themselves are in lib/areas.ts.
 */
export const AREAS = "Limpopo and Pretoria";

/** Base of operations, short form. */
export const BASE = "Polokwane, Limpopo";

/** Postal-style address lines, as published on the live site. */
export const ADDRESS_LINES = ["Mogaladi stand 287B", "Polokwane Mankweng", "Limpopo, South Africa"];

/**
 * Opening hours, as published on the live site — all three lines.
 *
 * An earlier version of this file carried only the weekday line, which made it
 * disagree with the Footer and ContactSection it was meant to replace. The
 * Footer was right; this file was the one that had dropped data.
 */
export const HOURS_LINES: ReadonlyArray<{ days: string; time: string }> = [
  { days: "Mon – Fri", time: "08:00 – 18:00" },
  { days: "Saturday", time: "09:00 – 16:00" },
  { days: "Sunday", time: "Emergency call-outs" },
];

/** One-line summary for tight spaces such as the hero. */
export const HOURS = "Mon – Fri 08:00–18:00 · Sat 09:00–16:00 · Sun emergencies";

/** The year the company says it started, from the live site's own copy. */
export const SINCE = 2011;

/**
 * What the company does, in plain words, for the hero and meta description.
 * Deliberately concrete: the services a customer would search for, not a
 * positioning statement.
 */
export const WHAT_WE_DO =
  "Cold rooms, refrigeration, electrical installations and certificates of compliance, air conditioning, commercial kitchen equipment repairs, and emergency call-outs.";
